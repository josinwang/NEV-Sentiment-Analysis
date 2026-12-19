import torch
from transformers import BertTokenizer, BertForSequenceClassification
from torch.utils.data import DataLoader
from com_model_bert import MultiLabelDataset, evaluate_model
from sklearn.metrics import f1_score
import pandas as pd
import numpy as np
import ast

# 8. Model evaluation
model_dir = '../../Model/bert_trained'  # Using saved model
model = BertForSequenceClassification.from_pretrained(model_dir)    # Setup model with saved
model.eval()  # Set to evaluation

# load tokenizer from saved model directory
tokenizer = BertTokenizer.from_pretrained(model_dir)    # Load tokenizer

# Get training data from local CSV file
eval_data_df = pd.read_csv('../data/test_data.csv')
eval_texts = eval_data_df['text'].tolist()
eval_labels = eval_data_df['labels'].apply(ast.literal_eval).tolist()     # Convert string to list

# Create dataset and dataloader for testing data
eval_dataset = MultiLabelDataset(eval_texts, eval_labels, tokenizer, max_len=200)
eval_dataloader = DataLoader(eval_dataset, batch_size=16, shuffle=True)  # Set batch size as 16

# Setup evaluation device GPU / CPU
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')  # Check GPU or CPU
model.to(device)  # Move model to GPU or CPU

# Get predict probability array and actual label array
all_preds, all_labels, acc, f1 = evaluate_model(model, eval_dataloader, threshold=0.5, device=device)

# Print message for output
print(f"Accuracy: {acc:.6f}, F1 Score: {f1:.6f}")