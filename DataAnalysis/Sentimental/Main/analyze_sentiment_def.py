# Import packages
import logging
import os
import pandas as pd
from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, model_validator
from openai import AsyncOpenAI
from tqdm.asyncio import tqdm
from string import Template
import instructor
import argilla as arg
import asyncio as asy
import json
# Import local PY
import CarComments.DataBase.Python.imp_db_def as dbd


# ===========================================================
# 0. Definition for configurations
# ===========================================================


# Class for output config
@dataclass
class LLMConfig:
    r"""
    # LLM parameters
    """
    model: str
    base_url: str
    api_key: str
    temperature: float
    thinking: bool
    sem: int
    source_sql: str
    output_prefix: str
    output_sql_set: str

# Class for source config
@dataclass
class ArgConfig:
    r"""
    # Argilla parameters
    """
    push: bool
    new_set: bool
    api_url: str
    api_key: str
    set_name: str

# Class for source config
@dataclass
class DataSource:
    r"""
    # Data source parameters
    """
    type: str
    file_path: str
    sql_path: str
    prompt_path: str

# Class for output config
@dataclass
class OutputConfig:
    r"""
    # Output parameters
    """
    log: bool
    batch_size: int
    save_json: bool
    save_csv: bool
    save_db: bool
    prefix: str
    json_folder: str
    csv_folder: str
    sql_path_val: str
    sql_path_asa: str
    sql_path_set: str

# Global parameters
log = False


# ===========================================================
# 1. Definition for common functions
# ===========================================================


# Definition for log file print
def start_log():
    # Global parameter
    global log
    # Set default log path
    log_path = Path(__file__).parent.parent / 'Logs'
    # Create folder if not exist
    log_path.mkdir(parents=True, exist_ok=True)
    # Get current timestamp
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    # Set full path of log file
    log_file_path = Path(log_path, f'log_{timestamp}.txt')
    # Configure logging parameters
    logging.basicConfig(
        # Parameters for logging
        filename=log_file_path,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='a',  # Add new, not overwritten
        encoding='utf-8'
    )
    # Change log
    log = True


# Definition for log file print
def print_message(message, console=True):
    # Check output
    if console:
        # Combine message
        full_message = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}: {message}"
        # Print message to console
        print(full_message)
    # Check log indicator
    if log:
        # Print to log file
        logging.info(message)


# Definition for generate batches
def iter_batches(data, batch_size):
    # Loop ranges with batch size
    for i in range(0, len(data), batch_size):
        # Calculate batch number
        batch_no = i // batch_size + 1
        # Return iter batch no and data
        yield batch_no, data[i:i + batch_size]


# Definition for generate batches
def get_next_batch_id(db):
    # Check DB connection
    if not db:
        # Raise runtime error
        raise RuntimeError(f'DB connection is None')
    # Try
    try:
        # Start DB transaction
        db.execute("BEGIN TRANSACTION")
        # Create sequence if not existing
        db.execute("CREATE SEQUENCE IF NOT EXISTS seq_int_bat_id START 1")
        # Execute SQL to get next Batch ID
        batch_id = db.execute("SELECT nextval('seq_int_bat_id')").fetchone()[0]
        # Commit DB update
        db.execute("COMMIT")
        # Return batch ID
        return batch_id
    # Except handling
    except Exception as e:
        # Rollback
        db.execute('ROLLBACK')
        # Print message
        print_message(f'Failed to get batch ID {e}')
        # Raise error to stop progress
        raise RuntimeError(f'Failed to get batch ID {e}') from e

# Definition for DB checkpoint
def db_checkpoint(db):
    # Check DB connection
    if not db:
        # Raise runtime error
        raise RuntimeError(f'DB connection is None')
    # Try
    try:
        # Execute check point
        db.execute('CHECKPOINT')
        # Print message
        print_message('Checkpoint completed successfully')
    # Exception handling
    except Exception as e:
        # Print message
        print_message(f'Checkpoint failed {e}')
        # Raise runtime error
        raise RuntimeError(f'Checkpoint failed {e}') from e

# ===========================================================
# 2. Definition class for structured output (Pydantic)
# ===========================================================


# Definition for aspect types
aspect_type = Literal[
    # Values here for pydantic validation
    "动力", "操控", "续航", "能耗", "补能",
    "智驾", "智能座舱", "外观", "内饰", "空间", "舒适性",
    "安全性", "质量可靠性", "配置", "价格", "售后服务", "品牌口碑", "其他"
]

# Definition for sentiment type
sentiment_type = Literal["正向", "负向", "中性"]


# Class definition for JSON fields for result analysis
class AnalysisResultItem(BaseModel):
    # Fields for output of sentiment analysis
    brand: str = Field(description="汽车品牌，如特斯拉、小米、比亚迪等")
    model: Optional[str] = Field(default=None, description="具体车型，如未提及则填null")
    aspect: aspect_type = Field(description="评价维度，只能从预定义维度列表中选一个")
    sentiment: sentiment_type = Field(description="情感极性：只能是正向、负向、中性")
    evidence: Optional[str] = Field(default=None, description="分类依据，提取观点词")


# Class definition for output tables from LLM
class CheckAnalysisResult(BaseModel):
    # Validity of comment
    validity: bool = Field(description="是否为有效汽车评论：true表示有效，false表示无效")
    # Invalid reason
    invalid_reason: Optional[str] = Field(
        # Default as None if no field input
        default=None, description="无效评论原因；仅当validity=false时填写，否则为null"
    )
    # List contains multiple sentimental analysis result
    analysis_result: List[AnalysisResultItem] = Field(
        # Default as empty list if no field input
        default_factory=list, description="有效评论的结构化分析结果；无效评论时必须为空列表"
    )
    # Call additional validation after model
    @model_validator(mode="after")
    # Functions for validation rules
    def check_consistency(self):
        # Check validity as True
        if self.validity:
            # Check invalid reason given
            if self.invalid_reason is not None:
                # Raise error message
                raise ValueError("当validity=true时，invalid_reason必须为null")
            # Check analysis result not given
            if not self.analysis_result:
                # Raise error message
                raise ValueError("当validity=true时，analysis_result不能为空")
        # Validity as False
        else:
            # Check invalid reason not given
            if not self.invalid_reason:
                # Raise error message
                raise ValueError("当validity=false时，invalid_reason必须提供")
            # Check analysis result given
            if self.analysis_result:
                # Raise error message
                raise ValueError("当validity=false时，analysis_result必须为空列表")
        # Return self
        return self


# ===========================================================
# 3. Initialize client for LLM API and Argilla
# ===========================================================


# Definition for LLM client initialization
def init_llm_client(llm_config):
    # Initialize LLM client
    print_message(f"Initializing LLM client, Url: {llm_config.base_url}")
    # Load environment
    load_dotenv()
    # Get actual API key from environment
    llm_api_key = os.getenv(llm_config.api_key)
    # Client define with instructor for LLM API Calling
    llm_client = instructor.from_openai(
        # API for Open AI (Compatible with Qwen/Deepseek)
        AsyncOpenAI(base_url=llm_config.base_url, api_key=llm_api_key),
        # Mode -> JSON / TOOLS / FUNCTIONS
        mode = instructor.Mode.JSON
    )
    # Return client
    return llm_client


# Definition for Argilla client initialization
def init_arg_client(arg_config):
    # Initialize LLM and Argilla clients
    print_message(f"Initializing argilla client, Url: {arg_config.api_url}")
    # Initialize client for Argilla (Api Url & API Key)
    arg_client = arg.Argilla(api_url=arg_config.api_url, api_key=arg_config.api_key)
    # Return client
    return arg_client


# ===========================================================
# 4. Definition for Argilla datasets
# ===========================================================


# Definition for argilla datasets
def set_argilla_dataset(client, config):
    # Get dataset based on set name
    dataset = client.datasets(config.set_name)
    # Check whether datasets already existed or not
    if dataset and config.new_set:
        # Delete datasets if already existed
        dataset.delete()
        # Set dataset to None
        dataset = None
    # Check dataset
    if not dataset:
        # Settings for argilla datasets
        settings = arg.Settings(
            # Fields definition
            fields=[
                # Add text fields
                arg.TextField(name="video_title", title="Video Title"),
                arg.TextField(name="user_comment", title="User Comment"),
            ],
            # Questions definition
            questions=[
                # Add questions
                arg.TextQuestion(
                    name="json_output",
                    title="审核并修改分析结果（JSON格式）",
                    description="请检查大模型抽取的品牌、车型、维度和情感。如有错漏，请直接修改下方（JSON）",
                    use_markdown=True
                )
            ]
        )
        # Define dataset with settings
        dataset = arg.Dataset(name=config.set_name, workspace="default", settings=settings)
        # Create dataset
        dataset.create()
    # Return for model
    return dataset


# ===========================================================
# 5. Functions read source data and prompt file
# ===========================================================


# Definition for reading comment file from CSV
def read_comment(data_source, db=None):
    # Check data source CSV
    if data_source.type.lower() == 'csv':
        # Get DF dictionary from CSV file
        df_dict = read_comment_file(data_source.file_path)
    # Data source from DB
    elif data_source.type.lower() == 'db':
        # Get DF dictionary from database
        df_dict = read_comment_db(db, data_source.sql_path)
    # Else
    else:
        # Raise error
        raise ValueError(f'Source type {data_source.type} is incorrect!')
    # Return dict
    return df_dict


# Definition for reading comment from CSV file
def read_comment_file(file):
    # Get current dictionary
    cur_path = Path(__file__).resolve().parent
    # Combine file directory
    file_path = cur_path.parent / file
    # Read raw data from local CSV file
    print_message(f"Reading data from CSV, f{file}")
    # Read CSV into pandas object
    df_file = pd.read_csv(file_path)
    # Test only first 100 rows
    df_dict = df_file.to_dict(orient='records')
    # Print message for reading result
    print_message(f"Total {len(df_dict)} records read from file")
    # Return dict
    return df_dict


# Definition for reading comment from DB
def read_comment_db(db, sql):
    # Check DB is not None
    if not db:
        # Raise error
        raise ValueError(f'DB connection is None')
    # Get current dictionary
    cur_path = Path(__file__).resolve().parent
    # Combine for SQL path
    sql_path = cur_path / sql
    # Read SQL file for script
    sql_script = sql_path.read_text(encoding='utf-8')
    # Read raw data from local CSV file
    print_message(f"Reading data from DB, {sql}")
    # Try
    try:
        # Execute SQL script
        df_dict = db.execute(sql_script).df().to_dict(orient='records')
        # Print message for reading result
        print_message(f"Total {len(df_dict)} records read from DB")
        # Return dict
        return df_dict
    # Exception handling
    except Exception as e:
        # Print message
        print_message(f"Error reading from DB: {e}")
        # Raise runtime error
        raise RuntimeError(f'Error reading from DB: {e}') from e


# Definition for reading prompt template from local file
def get_prompt_template(prompt):
    # Get current dictionary
    cur_path = Path(__file__).resolve().parent
    # Get prompt path
    prompt_path = cur_path.parent / prompt
    # Get prompt template content
    prompt_template = prompt_path.read_text(encoding='utf-8')
    # Return template
    return prompt_template


# ===========================================================
# 6. Functions for async calling to LLM API
# ===========================================================


# Async function definition for comment analysis
async def analyze_comments_run(client, config, template, bid, data):
    # Start async LLM processing for data labeling
    print_message(f"Batch {bid}: Start async LLM calling, Model: {config.model}")
    # Initial value
    tasks, results = ([], [])
    # Convert sem integer to object
    asy_sem = asy.Semaphore(config.sem)
    # Loop all rows from DF
    for raw in data:
        # Convert template to substitute dynamic fields
        message = Template(template).substitute(
            # Fill dynamic fields from raw dictionary
            title=raw['title'], description=raw['description'], tags=raw['tags'], comment=raw['comment']
        )
        # Get API parameters
        api_kwargs = create_api_kwargs(config, message)
        # Create async task with client, sem, message and raw data
        task = asy.create_task(chat_with_model(client, api_kwargs, asy_sem, raw))
        # Append to task list
        tasks.append(task)
    # Get current timestamp
    start_time = datetime.now()
    # Convert to string format
    start_time_f = start_time.strftime('%Y-%m-%d %H:%M:%S')
    # Create tqdm processing bar for async tasks
    for completed_task in tqdm(asy.as_completed(tasks), total=len(tasks), desc=f"{start_time_f}, Batch {bid}: Processing"):
        # Get raw data and json output from async task
        raw = await completed_task
        # Print message
        print_message(f"Title: {raw['title']}, Comment: {raw['comment']}", False)
        # Print message
        print_message(f"JSON output: {raw['json_output']}", False)
        # Check json output not None:
        if raw['json_output']:
            # Append to result table
            results.append(raw)
    # Print message
    print_message(f"Batch {bid}, LLM finished, Total time: {datetime.now() - start_time}")
    # Return result list
    return results


# Definition for API parameters preparation
def create_api_kwargs(config, message):
    # Create API parameters dictionary
    api_kwargs = {
        # Give model name
        "model": config.model,
        # Give role and question content
        "messages": [{"role": "user", "content": message}],
        # Reasoning effort (high/max)
        "reasoning_effort": "high",
        # Control thinking model enabled
        "extra_body": {"thinking": {"type": "disabled"}},
        # Define response format from model
        "response_format": {'type': 'json_object'},
        # Response format by user-defined pydantic structure
        "response_model": CheckAnalysisResult,
        # Stream output
        "stream": False,
        # Maximum retry times
        "max_retries": 3
    }
    # Check temperature from Config
    if hasattr(config, 'temperature') and config.temperature is not None:
        # Give temperature as well
        api_kwargs["temperature"] = config.temperature
    # Check think enablement
    if hasattr(config, 'thinking'):
        # Check the parameter
        think_type = "enabled" if config.thinking else "disabled"
        # Give thinking parameter
        api_kwargs["extra_body"]["thinking"] = {"type": think_type}
    # Return API kwargs
    return api_kwargs


# Async function definition for comment analysis
async def chat_with_model(client, api_kwargs, sem, raw):
    # Get semaphore for async calling
    async with sem:
        # Try with exceptions
        try:
            # Start chat from LLM client (with instructor)
            parsed, completion = await client.chat.completions.create_with_completion(**api_kwargs)
            # Get validated json_output and convert dict
            raw['json_output'] = parsed.model_dump()
            # Get complete response message
            msg = completion.choices[0].message
            # Get reasoning content from message
            reasoning_content = getattr(msg, 'reasoning_content', None)
            # Check reasoning content
            if reasoning_content is None and hasattr(msg, 'model_extra'):
                # Get reasoning content from model extra
                reasoning_content = msg.model_extra.get('reasoning_content')
            # Fill reasoning content from LLM response
            raw['reasoning_content'] = reasoning_content
        # Exception handling
        except Exception as e:
            # Get comment preview from raw data
            comment_preview = raw.get('comment', 'Unknown comment')[:20]
            # Print error message
            print_message(f"Error processing comment: {comment_preview}... Error: {e}")
            # Return empty list
            raw['json_output'], raw['reasoning_content'] = None, None
        # Return
        return raw


# ===========================================================
# 7. Functions for argilla records push to datasets
# ===========================================================


# Definition for argilla record creation
def push_argilla_records(dataset, results):
    # Create argilla record and push to dataset...
    print_message(f"Pushing records to argilla")
    # Initial pushing table
    records_to_push = []
    # Loop each JSON output from result list
    for raw in results:
        # Convert json output to JSON format
        json_output = json.dumps(raw['json_output'], ensure_ascii=False, indent=4)
        # Build argilla record
        record = arg.Record(
            # With structured fields
            fields={"video_title": raw['title'], "user_comment": raw['comment']},
            # As suggestion of LLM prediction
            suggestions=[arg.Suggestion(question_name="json_output",value=json_output)]
        )
        # Append to records pushing table
        records_to_push.append(record)
    # Upload to argilla dataset with batches
    dataset.records.log(records_to_push)
    # Print successful message
    print_message(f"Successfully pushed {len(records_to_push)} records to Argilla")


# ===========================================================
# 8. Functions for result handling (CSV/JSON/DB)
# ===========================================================


# Definition for batch result handling to outputs
def handle_batch_outputs(bid, results,output,db=None, dataset=None):
    # Check results list
    if not results:
        # Print message
        print_message(f'Batch {bid}: No results found!')
        # Return
        return
    # Print message
    print_message(f'Batch {bid}: Start to handle batch outputs')
    # Check JSON parameter
    if output.save_json:
        # Loop all result data
        for raw in results:
            # Save to JSON format
            save_to_json(bid, raw, output)
    # Check CSV parameter
    if output.save_csv:
        # Save results to CSV file
        save_to_csv(bid, results, output)
    # Check DB parameter:
    if output.save_db:
        # Save results to DuckDB
        save_to_db(bid, results, output, db)
    # Check argilla parameter
    if dataset:
        # Collect records and push them to argilla dataset
        push_argilla_records(dataset, results)


# Definition for save to JSON file
def save_to_json(bid, raw, output):
    # Get current dictionary
    cur_path = Path(__file__).resolve().parent
    # Get target output folder
    file_path = cur_path.parent / output.json_folder
    # Create folder if folder not exist
    file_path.mkdir(parents=True, exist_ok=True)
    # Get current timestamp
    timestamp_str = datetime.now().strftime('%Y%m%d%H%M%S')
    # Set file name
    filename = f"{output.prefix}_{bid}_{raw['DSID']}_{raw['comment_id']}_{timestamp_str}.json"
    # Get target output folder
    file_path = file_path / filename
    # Start to create JSON file
    with open(file_path, 'w', encoding='utf-8') as file:
        # Convert raw dict to JSON and write to file
        json.dump(raw, file, ensure_ascii=False, indent=4)
    # Print message
    print_message(f"Batch {bid}: Successfully saved JSON file {filename}")


# Definition for save to CSV file
def save_to_csv(bid, results, output):
    # Get current dictionary
    cur_path = Path(__file__).resolve().parent
    # Get target output folder
    file_path = cur_path.parent / output.csv_folder
    # Create folder if folder not exist
    file_path.mkdir(parents=True, exist_ok=True)
    # Get current timestamp
    timestamp_str = datetime.now().strftime('%Y%m%d%H%M%S')
    # Set file name
    filename = f"LLM_Output_{output.prefix}_{bid}_{timestamp_str}.csv"
    # Get target output folder
    file_path = file_path / filename
    # Get DF object based on results list
    df_output = pd.DataFrame(results)
    # Convert json output back to JSON format
    df_output['json_output'] = df_output['json_output'].apply(lambda x: json.dumps(x, ensure_ascii=False))
    # Save to CSV file
    df_output.to_csv(file_path, index=False, encoding='utf-8-sig')
    # Print message
    print_message(f'Batch {bid}: Successfully saved CSV file {filename}')


# Definition for save to Duck DB
def pre_db_df(results, output):
    # Convert results to DF (Expand json output to 1st level)
    df_comments_val = pd.json_normalize(results, max_level=1)
    # Fill needed columns from existing DF object
    df_comments_val['llm_model'] = output.prefix
    df_comments_val['validity'] = df_comments_val['json_output.validity']
    df_comments_val['invalid_reason'] = df_comments_val['json_output.invalid_reason']
    # Convert results to DF (Expand analysis_result with meta fields)
    df_comments_asa = pd.json_normalize(
        # Fill parameters
        results,                                                # List with dict
        record_path=['json_output', 'analysis_result'],         # Record path for expand
        meta = ['seed', 'video_id', 'comment_id'],              # Outside fields to be kept
        errors = 'ignore',                                      # Ignore errors
    )
    # Fill needed columns from existing DF object
    df_comments_asa['llm_model'] = output.prefix
    # Return
    return df_comments_val, df_comments_asa


# Definition for save to Duck DB
def save_to_db(bid, results, output, db):
    # Check DB connection
    if not db:
        # Raise runtime error
        raise RuntimeError(f'DB connection is None')
    # Prepare DF objects for DB update
    df_comments_val, df_comments_asa = pre_db_df(results, output)
    # Get current dictionary
    cur_path = Path(__file__).resolve().parent
    # Try
    try:
        # Start DB transaction
        db.execute("BEGIN TRANSACTION")
        # Read SQL Scripts from path
        sql_path = cur_path / output.sql_path_val
        sql_script = sql_path.read_text(encoding='utf-8')
        # Execute SQL scripts with DF objects
        dbd.execute_sql(db, sql_script, df_comments_val, 'df_comments_val', console=False)
        # Read SQL Scripts from path
        sql_path = cur_path / output.sql_path_set
        sql_script = sql_path.read_text(encoding='utf-8')
        # Execute SQL scripts with DF objects
        dbd.execute_sql(db, sql_script, df_comments_val, 'df_datasets', console=False)
        # Check DF for ASA items
        if not df_comments_asa.empty:
            # Read SQL Scripts from path
            sql_path = cur_path / output.sql_path_asa
            sql_script = sql_path.read_text(encoding='utf-8')
            # Execute SQL scripts with DF objects
            dbd.execute_sql(db, sql_script, df_comments_asa, 'df_comments_asa', console=False)
        # Commit DB update
        db.execute("COMMIT")
        # Print message
        print_message(f"Batch {bid}: Successfully updated to DB")
    # Exception handling
    except Exception as e:
        # Roll back DB update
        db.execute("ROLLBACK")
        # Print message
        print_message(f'Batch {bid}: Failed to update to DB')
        # Raise error
        raise RuntimeError(f'Batch {bid}: Failed to update to DB {e}') from e