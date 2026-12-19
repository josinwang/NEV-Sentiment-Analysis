# Import packages
import asyncio as asy
from datetime import datetime
import analyze_sentiment_def as asd
import CarComments.DataBase.Python.imp_db_def as dbd

# ===========================================================
# Input parameters with default value
# ===========================================================

# API parameters for LLM Deepseek
llm_config_deepseek = asd.LLMConfig(
    # LLM DeepSeek                                                      # Doc: https://api-docs.deepseek.com/zh-cn/
    # model = 'deepseek-v4-flash'                                       # Deepseek-V4-Flash
    model = 'deepseek-v4-pro',                                          # Deepseek-V4-Pro
    base_url = 'https://api.deepseek.com',                              # DeepSeek API for OPEN AI
    api_key = 'DEEPSEEK_API_KEY',                                       # DeepSeek API key environment
    temperature = 1,                                                    # DeepSeek (Default = 1)
    thinking = True,                                                       # Think enablement
    # Function parameters
    sem = 5,                                                            # Max sem number for API call
    source_sql = r'SQL\select_datasets_ds_val.sql',                     # Source SQL path for Deepseek
    output_prefix = 'DS',                                               # Output file prefix for Deepseek
    output_sql_set = r'SQL/update_lab_datasets_ds.sql',                 # Output SQL update for dataset
)

# API Parameters for LLM Qwen
llm_config_qwen = asd.LLMConfig(
    # LLM QwenAI                                                        # Doc: https://platform.qianwenai.com/home
    model = 'qwen3.7-plus',                                             # Qwen3.7-plus
    base_url = 'https://dashscope.aliyuncs.com/compatible-mode/v1',     # Base URL for Qwen
    api_key = 'DASHSCOPE_API_KEY',                                      # Qwen API key environment
    temperature = 0.3,                                                  # Qwen (Default = 0)
    thinking = False,                                                      # Think enablement
    # Function parameters
    sem = 5,                                                            # Max sem number for API call
    source_sql = r'SQL\select_datasets_qw.sql',                         # Source SQL path for Deepseek
    output_prefix = 'QW',                                               # Output file prefix for Deepseek
    output_sql_set = r'SQL/update_lab_datasets_qw.sql',                 # Output SQL update for dataset
)

# Default LLM model and parameters
llm_config = llm_config_qwen

# Prepare parameters for Argilla
arg_config = asd.ArgConfig(
    # Argilla parameters
    push = False,
    new_set = False,
    api_url = 'http://localhost:6900',
    api_key = 'argilla.apikey',                                 # Copy from Angilla settings
    set_name = 'comments_analysis',
)

# Default parameters for data source
data_source = asd.DataSource(
    # Data source parameters
    type = 'DB',                                                # CSV / DB
    file_path = r'Data\Source\Example_Test.csv',                # File path
    sql_path = llm_config.source_sql,                           # SQL for source select
    prompt_path = r'Data\Prompt\prompt_template_v4.2.txt',      # Prompt file
)

# Parameters for output handling
output = asd.OutputConfig(
    # Output parameters
    log = True,
    batch_size = 20,                                              # Batch run use 20
    save_json = True,
    save_csv = True,
    save_db = True,
    prefix = llm_config.output_prefix,                           # Prefix for output file (JSON/CSV)
    json_folder = r'Data\Output\JSON',
    csv_folder = r'Data\Output\CSV',
    sql_path_val = r'SQL/insert_lab_comments_val.sql',           # SQL path for validity insert
    sql_path_asa = r'SQL/insert_lab_comments_asa.sql',           # SQL path for asa insert
    sql_path_set = llm_config.output_sql_set,                    # SQL path for dataset update
)


# ===========================================================
# Main process: Read data -> Batch run (LLM) -> Output save
# ===========================================================


# Main function
def analyze_comments():

    # Start log printing
    if output.log: asd.start_log()
    # Get clients based on API Url and API Key
    llm_client = asd.init_llm_client(llm_config)
    # Get initial argilla dataset
    arg_dataset = None
    # Check argilla update indicator
    if arg_config.push:
        # Get clients based on API Url and API Key
        arg_client = asd.init_arg_client(arg_config)
        # Set dataset based on config parameters
        arg_dataset = asd.set_argilla_dataset(arg_client, arg_config)

    # Start DB connection
    db_connect = dbd.connect_db(raise_error=True, console=False)
    # Get comment data from local file to dict
    data_dict = asd.read_comment(data_source, db_connect)
    # Read prompt template
    template = asd.get_prompt_template(data_source.prompt_path)

    # Loop iterative batches with data and size
    for batch_no, batch_data in asd.iter_batches(data_dict, output.batch_size):
        # Get start time
        start_time = datetime.now()
        # Get batch number from DB
        batch_id = asd.get_next_batch_id(db_connect)
        # Print message
        asd.print_message(f'Batch {batch_id}: Started, total {len(batch_data)} records')
        # Async run to get result list from LLM chat response
        batch_results = asy.run(asd.analyze_comments_run(llm_client, llm_config, template, batch_id, batch_data))
        # Handling batch results to outputs
        asd.handle_batch_outputs(batch_id, batch_results, output, db_connect, arg_dataset)
        # Print message
        asd.print_message(f'Batch {batch_id}: Finished, total time {datetime.now() - start_time}')
        # Check batch no
        if output.save_db and batch_no % 10 == 0:
            # Execute checkpoint to update DB file
            asd.db_checkpoint(db_connect)

    # Close DB connection
    db_connect.close()

# Run main function
if __name__ == "__main__":
    # Async run
    analyze_comments()