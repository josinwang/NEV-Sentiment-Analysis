# Import packages
from transformers import AutoTokenizer, AutoModel
from pathlib import Path

# model_name = "hfl/chinese-macbert-base"
model_name = "google-bert/bert-base-chinese"
save_folder = r'..\..\Model\bert-base-chinese'

save_path = (Path(__file__).parent / save_folder).resolve()
save_path.mkdir(parents=True, exist_ok=True)

print("Start downloading model and tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModel.from_pretrained(model_name)

print("Start saving to local folder...")

tokenizer.save_pretrained(save_path)
model.save_pretrained(save_path)

print("Save successfully!")