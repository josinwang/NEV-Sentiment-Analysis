# Import packages
from openai import OpenAI
from string import Template
from dotenv import load_dotenv
import os
# Local packages
import analyze_sentiment_def as acd
import CarComments.DataBase.Python.imp_db_def as dbd

# Initial LLM parameters
model = 'deepseek-v4-pro'                               # Deepseek-V4-Pro
base_url = 'https://api.deepseek.com'                   # DeepSeek API for OPEN AI
api_key = 'DEEPSEEK_API_KEY'                            # DeepSeek API key environment
# Other parameters
sql_path = r'SQL/select_datasets_ds_ts.sql'             # SQL path
prompt_path = r'Data\Prompt\prompt_template_v4.1.txt'   # Prompt file

load_dotenv()
# Get API key
api_key = os.getenv(api_key, None)
# Initialize client
client = OpenAI(base_url=base_url, api_key=api_key)
# Get DB connection
db_connect = dbd.connect_db()
# Get source data dict
df_dict = acd.read_comment_db(db_connect, sql_path)
# Get template
template = acd.get_prompt_template(prompt_path)

# Loop all rows from DF
for raw in df_dict:
    # Convert template to substitute dynamic fields
    message = Template(template).substitute(
        # Fill dynamic fields from raw dictionary
        title=raw['title'], description=raw['description'], tags=raw['tags'], comment=raw['comment']
    )
    # Start chat from LLM client (with instructor)
    # noinspection PyTypeChecker
    response = client.chat.completions.create(
        # Replace model name
        model=model,
        # Replace role and question content
        messages=[{"role": "user", "content": message}],
        # Stream output
        stream=False,
        # Temperature
        # temperature=0.2,
        # Reasoning effort (high/max)
        reasoning_effort="high",
        # Control thinking model enabled
        extra_body={"thinking": {"type": "enabled"}},
        # Define response format from model
        response_format={'type': 'json_object'}
    )
    # Get content
    content = response.choices[0].message.content
    # Print message
    print(content)
    # Get reasoning content
    reasoning_content = response.choices[0].message.reasoning_content
    # Print reasoning
    print(reasoning_content)