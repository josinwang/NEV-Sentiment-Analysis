# Import packages
import torch
from torch.utils.data import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, DataCollatorWithPadding
from tqdm import tqdm
from torch.optim import AdamW
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from pathlib import Path
import pandas as pd
from datetime import datetime
import logging


# ===========================================================
# Definition for Common functions
# ===========================================================

# Log control
log = False

# Definition for log file print
def start_log(folder):
    # Global parameter
    global log
    # Set default log path
    log_path = Path(__file__).resolve().parent / folder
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
        encoding='utf-8',
        force=True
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


# ===========================================================
# Definition for get source datas
# ===========================================================


# Definition for get train data
def load_train_data(folder, prefix, version):
    # Print message
    print_message(f'Start loading source data, prefix {prefix}...')
    # Get current path
    cur_path = Path(__file__).resolve().parent
    # Get source file path based on prefix and version
    file_path = (cur_path / folder / f'{prefix}_{version}.csv').resolve()
    # Read CSV files
    df_data = pd.read_csv(file_path, encoding='utf-8-sig')
    # Set required columns
    required_columns = {'text', 'label'}
    # Get missing columns
    missing_columns = required_columns - set(df_data.columns)
    # Check missing columns
    if missing_columns:
        # Print message
        print_message(f'Missing columns: {missing_columns}')
        # Raise error message
        raise ValueError(f'Missing columns: {missing_columns}')
    # Get texts and labels
    texts = df_data['text'].fillna('').tolist()
    labels = df_data['label'].astype(int).tolist()
    # Check labels
    invalid_labels = set(labels) - {0, 1}
    # Check invalid labels
    if invalid_labels:
        # Print message
        print_message(f'Invalid labels: {invalid_labels}')
        # Raise error message
        raise ValueError(f'Invalid labels: {invalid_labels}')
    # Return
    return df_data, texts, labels


# ===========================================================
# Definition for dataset object
# ===========================================================

# Define for Dataset
class SingleLabelDataset(Dataset):

    # Define initial dataset attribute
    def __init__(self, texts, labels, tokenizer, max_len):
        """
        # Initialize the dataset class to load texts and labels.
        # param texts: A list of text samples (sentences).
        # param labels: A list of labels in single format (e.g., 0/1).
        # param tokenizer: The BERT tokenizer used to process the texts.
        # param max_len: The maximum length of the input text.
        """
        self.texts = texts                          # Store texts
        self.labels = labels                        # Store labels
        self.tokenizer = tokenizer                  # Store the tokenizer
        self.max_len = max_len                      # Set the maximum input length

    def __len__(self):
        """
        Return dataset length
        """
        return len(self.texts)

    def __getitem__(self, item):
        # Get text, label per each item
        texts = self.texts[item]                     # Get item text
        labels = self.labels[item]                   # Get item label
        # Encode item data through BERT Tokenizer
        encoding = self.tokenizer(
            # Parameters
            texts,                                   # Input text
            add_special_tokens=True,                 # Add special token，like [CLS] and [SEP]
            max_length=self.max_len,                 # Maximum length
            truncation=True,                         # Truncate once exceed maximum length
            padding=False,                           # Not add padding during tokenizer
        )
        # Get encoded input id and attention mask
        input_ids = encoding['input_ids']
        attention_mask = encoding['attention_mask']
        labels = torch.tensor(labels, dtype=torch.long)
        # Return dictionary
        return {
            'input_ids': input_ids,
            'attention_mask': attention_mask,
            'labels': labels
        }

# ===========================================================
# Definition for model build
# ===========================================================


# Definition to build model
def build_model(model_dir, num_labels=2, learning_rate=2e-5):
    """
    # Build model
    # param path:  path
    # param num_labels: Default 2 for 0-1 single label
    # param optimizer: Optimizer
    # return: return data
    """
    # Print message
    print_message(f'Start to build model, path {model_dir}')
    # Current path
    cur_path = Path(__file__).resolve().parent
    # Prepare model path
    model_path = (cur_path / model_dir).resolve()
    # Create Model for text classification
    model = AutoModelForSequenceClassification.from_pretrained(
        # Parameters
        model_path,                                         # Model path
        num_labels=num_labels,                              # Number of labels
        problem_type="single_label_classification"          # Model type
    )
    # Load Chinese tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    # Setup optimize with AdamW，learning as 2e-5
    optimizer = AdamW(model.parameters(), lr=learning_rate, weight_decay=0.01)
    # noinspection PyTypeChecker
    data_collator = DataCollatorWithPadding(tokenizer=tokenizer, return_tensors="pt")
    # Return output
    return model, tokenizer, optimizer, data_collator

# Definition to load trained model
def load_model(path):
    """
    # Load model
    # param path:  path
    # return: return data
    """
    # Print message
    print_message(f'Start to load model, path {path}')
    # Current path
    cur_path = Path(__file__).resolve().parent
    # Prepare model path
    model_path = (cur_path / path).resolve()
    # Create Model for text classification
    model = AutoModelForSequenceClassification.from_pretrained(model_path)
    # Load Chinese tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    # Create data collator
    # noinspection PyTypeChecker
    data_collator = DataCollatorWithPadding(tokenizer=tokenizer, return_tensors="pt")
    # Return output
    return model, tokenizer, data_collator


# ===========================================================
# Definition for model training
# ===========================================================


# Definition for Bert model training
def train_model_epoch(model, dataloader, optimizer, device, epochs, epoch):
    """
    # Train model
    # param model: Pre-trained BERT model
    # param dataloader: DataLoader for training data
    # param optimizer: Optimizer
    # param device: Device，GPU / CPU
    # param epochs: Training epochs，default as 3
    # return: return data
    """
    # Print message
    print_message(f'Epoch {epoch}: Start training, total {epochs} epochs')
    # Start model train
    model.train()
    # Initial value
    batch_count, total_loss, total_correct, total_samples = (0,0,0,0)
    all_labels, all_preds = [], []
    # Get start time
    start_time = datetime.now()
    # Convert to string
    start_time_f = start_time.strftime('%Y-%m-%d %H:%M:%S')
    # Create processing bar object
    with tqdm(dataloader, desc=f"{start_time_f}: Epoch {epoch}: Training", unit="batch") as pbar:
        # Loop batch from Dataset
        for batch in pbar:
            # Batch count
            batch_count += 1
            # Get encoded input, attention mask and labels to device
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)
            # Clear gradient
            optimizer.zero_grad()
            # Get output from Model
            outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            # Get calculated loss & score
            loss = outputs.loss
            logits = outputs.logits
            # Update model parameters
            loss.backward()                                                     # Backward for grad calculation
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)    # Reduce grad ranges less than 1
            optimizer.step()                                                    # Update Model parameters
            # Get prediction list from result
            preds = torch.argmax(logits.detach(), dim=1)                        # Detach: no need for grad
            all_labels.extend(labels.cpu().numpy())                             # Extend actual label list
            all_preds.extend(preds.cpu().numpy())                               # Extend perdiction list
            # Calculate total loss & acc data
            total_loss += loss.item()
            total_correct += (preds == labels).float().sum().item()             # Get total correct labels
            total_samples += labels.size(0)                                     # Calculate total samples
            # Calculate accuracy and average loss
            train_acc = total_correct / total_samples
            avg_loss = total_loss / batch_count
            # Update processing bar
            pbar.set_postfix(acc=f"{train_acc:.6f}",loss=f"{avg_loss:.6f}")
    # Check batch count
    if batch_count == 0:
        # Print message
        print_message(f'Dataloader is empty.')
        # Raise value error
        raise ValueError(f'Dataloader is empty.')
    # Calculate precision, recall and F1 score
    precision_valid, recall_valid, f1_valid, _ = precision_recall_fscore_support(
        # Fill parameters
        all_labels,
        all_preds,
        average="binary",
        pos_label=1,
        zero_division=0
    )
    # End time
    total_time = datetime.now() - start_time
    # Print message
    print_message(f'Epoch {epoch}: Training metrix, train_loss {avg_loss:.6f}, train_acc {train_acc:.6f}')
    print_message(f'Epoch {epoch}: Finished training, total time: {str(total_time)}')
    # Return dictionary
    return {
        "epoch": epoch,                                                         # N epoch
        "train_loss": avg_loss,                                                 # Average loss
        "train_acc": train_acc,                                                 # Total accuracy
        "precision_valid": precision_valid,                                     # Precision
        "recall_valid": recall_valid,                                            # Recall
        "f1_valid": f1_valid,                                                   # F1 Score
        "total_time": total_time                                                # Total time
    }


# ===========================================================
# Definition for model evaluation
# ===========================================================


# Definition for Bert model evaluation
def eval_model_epoch(model, dataloader, device, epoch):
    """
    # Train model
    # param model: Pre-trained BERT model
    # param dataloader: DataLoader for testing data
    # param device: Device，GPU / CPU
    # return: return data
    """
    # Print message
    print_message(f'Epoch {epoch}: Start evaluation...')
    # Start model evaluation
    model.eval()
    # Initialize values
    total_loss, batch_count = 0.0, 0
    # Initialize lists
    all_labels, all_preds = [], []
    # Initialize time
    start_time = datetime.now()
    # Convert to string
    start_time_f = start_time.strftime('%Y-%m-%d %H:%M:%S')
    # Start model evaluation no gradient
    with torch.no_grad():
        # Add to processing bar tqdm
        with tqdm(dataloader, desc=f"{start_time_f}: Epoch {epoch}: Evaluating", unit="batch") as pbar:
            # Loop testing dataloader
            for batch in pbar:
                # Batch counts
                batch_count += 1
                # Prepare model input data
                input_ids = batch['input_ids'].to(device)               # Get input id to GPU/CPU
                attention_mask = batch['attention_mask'].to(device)     # Get attention mask to GPU/CPU
                labels = batch['labels'].to(device)                     # Get labels to GPU/CPU
                # Get output from model
                outputs = model(
                    # Parameters
                    input_ids=input_ids,                                # Input id to model
                    attention_mask=attention_mask,                      # Input attention mask to model
                    labels=labels                                       # Input labels
                )
                # Get predict result array
                loss = outputs.loss
                logits = outputs.logits                                 # Get original score from output
                # Get predict result array
                probs = torch.softmax(logits, dim=1)                    # Convert to probability
                preds = torch.argmax(logits, dim=1)                     # Get nax prob and convert to 0-1
                # Calculate total loss
                total_loss += loss.item()                               # Convert tensor to value
                # Collect to whole result array
                all_labels.extend(labels.cpu().numpy())                 # Collect actual labels array
                all_preds.extend(preds.cpu().numpy())                   # Extend predict list to whole array
                # Set processing bar status
                pbar.set_postfix(samples=len(all_preds))
    # Check batch count
    if batch_count == 0:
        # Print message
        print_message(f'Dataloader is empty.')
        # Raise value error
        raise ValueError(f'Dataloader is empty.')
    # Calculate average loss and accuracy
    avg_loss = total_loss / batch_count
    acc = accuracy_score(all_labels, all_preds)
    # Calculate F1 score
    precision, recall, f1, _ = precision_recall_fscore_support(
        # Parameters
        all_labels,
        all_preds,
        average="binary",                                       # Used for 0-1 classification
        pos_label=1,                                            # For valid label (0-invalid, 1-valid)
        zero_division=0                                         # Reset precision 0 once exceptional
    )
    # Total time
    total_time = datetime.now() - start_time
    # Print message
    print_message(f'Epoch {epoch}: Finished evaluation, total time {total_time}')
    # Return dictionary
    return {
        "epoch": epoch,
        "eval_loss": avg_loss,
        "eval_acc": acc,
        "precision_valid": precision,                           # Precision = TP / (TP + FP), actual valid / perdict valid
        "recall_valid": recall,                                 # Recall = TP / (TP + FN), perdict valid / actual valid
        "f1_valid": f1,
        "total_time": total_time
    }


# Definition for label predict based on input single text
def predict_label(text, model, tokenizer, device, max_len):
    """
    # Label predict for single text
    # param text: Input text
    # param model: Trained Bert model
    # param tokenizer: BERT tokenizer
    # param device: Device，cuda or cpu
    # param max_len: Max length of input text
    # param threshold: Threshold for label predict
    # return: Return label list
    """
    # Model evaluation type
    model.eval()
    # Encode for input text
    inputs = tokenizer(
        # Parameters
        text,
        add_special_tokens=True,                    # Add special token [CLS], [SEP]
        padding='max_length',                       # Add to max_len
        truncation=True,                            # Truncate once exceed maximum length
        max_length=max_len,
        return_tensors='pt'                         # Return PT tensor
    )
    # Move encoded input ID and attention to local device
    input_ids = inputs['input_ids'].to(device)
    attention_mask = inputs['attention_mask'].to(device)
    # Start predict
    with torch.no_grad():
        # Get output from model running
        outputs = model(input_ids=input_ids, attention_mask=attention_mask)
        # Get original score from output
        logits = outputs.logits  # Original score
    # Get predict result array
    probs = torch.softmax(logits, dim=1).cpu().numpy()[0]            # Convert to probability
    pred = torch.argmax(logits, dim=1).cpu().numpy()[0]              # Get nax prob and convert to 0-1
    # Return to output
    return probs, pred


# Definition for model prediction
def predict_model_epoch(model, dataloader, device, epoch=0):
    """
    # Train model
    # param model: Pre-trained BERT model
    # param dataloader: DataLoader for testing data
    # param device: Device，GPU / CPU
    # return: return data
    """
    # Print messages
    print_message(f'Epoch {epoch}: Start prediction...')
    # Start model evaluation
    model.eval()
    # Initialize lists
    all_preds, all_probs_valid = [], []
    # Initialize time
    start_time = datetime.now()
    # Convert to string
    start_time_f = start_time.strftime('%Y-%m-%d %H:%M:%S')
    # Start model evaluation no gradient
    with torch.no_grad():
        # Add to processing bar tqdm
        with tqdm(dataloader, desc=f"{start_time_f}: Epoch {epoch}: Predicting", unit="batch") as pbar:
            # Loop testing dataloader
            for batch in pbar:
                # Prepare model input data
                input_ids = batch['input_ids'].to(device)               # Get input id to GPU/CPU
                attention_mask = batch['attention_mask'].to(device)     # Get attention mask to GPU/CPU
                # Get output from model
                outputs = model(
                    # Parameters
                    input_ids=input_ids,                                # Input id to model
                    attention_mask=attention_mask,                      # Input attention mask to model
                )
                # Get predict logits
                logits = outputs.logits                                 # Get original score from output
                # Get predict result array
                probs = torch.softmax(logits, dim=1)                    # Convert to probability
                preds = torch.argmax(logits, dim=1)                     # Get nax prob and convert to 0-1
                # Collect to whole result array
                all_preds.extend(preds.cpu().numpy())                   # Extend predict list to whole array
                all_probs_valid.extend(probs[:, 1].cpu().numpy())       # Extend probability list (1 for valid)
                # Set processing bar status
                pbar.set_postfix(samples=len(all_preds))
    # Total time
    total_time = datetime.now() - start_time
    # Print message
    print_message(f'Epoch {epoch}: Finished prediction, total time {total_time}')
    # Return dictionary
    return {
        "preds": all_preds,
        "probs_valid": all_probs_valid,
        "total_time": total_time
    }


# ===========================================================
# Definition for model saving
# ===========================================================


# Definition for metrix saving
def save_metrix(metrix_list, folder, prefix, version):
    # Current directory
    cur_dir = Path(__file__).resolve().parent
    # Get target path
    metrix_path = (cur_dir / folder / f'{prefix}_{version}.csv').resolve()
    # Check whether exist or not
    metrix_path.parent.mkdir(parents=True, exist_ok=True)
    # Convert metrix list to DF
    df_metrix = pd.DataFrame(metrix_list)
    # Save to CSV file
    df_metrix.to_csv(metrix_path, encoding='utf-8-sig', index=False)
    # Print message
    print_message(f'Metrix list saved to {metrix_path}')


# Definition for metrix saving
def save_model(model, tokenizer, folder, epoch_ver):
    # Current directory
    cur_dir = Path(__file__).resolve().parent
    # Get target path
    model_path = (cur_dir / folder / epoch_ver).resolve()
    # Create path if not exist
    model_path.mkdir(parents=True, exist_ok=True)
    # Save model
    model.save_pretrained(model_path)
    # Save tokenizer
    tokenizer.save_pretrained(model_path)
    # Print message
    print_message(f'Train model saved to {model_path}')