# Import packages
import torch
from torch.utils.data import DataLoader
# Import local packages
import com_model_bert as mbd

# ================================================================
# Input parameters with default value
# ================================================================

# Model parameters
model_ver = 'macbert'
pre_model_dir = r'..\..\Model\chinese-macbert-base'
train_model_dir = r'..\..\Model\chinese-macbert-base-ft-v2'
metrix_dir = r'..\..\Data\Metrix'

# Data parameters
data_folder = r'..\..\Data\Train'
data_version = 'v2'

# Training parameters
max_len = 256                       # 192 / 256， 85%:164, 98%:214, 99%:270
batch_size = 16                     # 16 / 32
epochs = 5
learning_rate = 2e-5

# Other parameters
enable_eval = True

# Log parameters
log = True
log_folder = r'..\..\Logs'


# ================================================================
# Main process: Train Data -> Build Model -> Train Model -> Save
# ================================================================

# Def for main
def train_model():

    # Check log and activate
    if log: mbd.start_log(log_folder)

    # Load Bert model tokenizer, classification model and optimizer
    model, tokenizer, optimizer, data_collator = mbd.build_model(pre_model_dir, num_labels=2, learning_rate=learning_rate)

    # Get training data from local CSV file
    df_train_data, train_texts, train_labels = mbd.load_train_data(data_folder, 'train_data', data_version)
    # Create dataset class with text and labels
    train_dataset = mbd.SingleLabelDataset(train_texts, train_labels, tokenizer, max_len=max_len)
    # Create dataloader objects (batch_size as 16, random data)
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, collate_fn=data_collator)

    # Initial evaluation loader
    eval_loader = None
    # Check evaluation indicator
    if enable_eval:
        # Get evaluation data from local CSV file
        df_eval_data, eval_texts, eval_labels = mbd.load_train_data(data_folder, 'eval_data', data_version)
        # Create dataset class with text and labels
        eval_dataset = mbd.SingleLabelDataset(eval_texts, eval_labels, tokenizer, max_len=max_len)
        # Create dataloader objects (batch_size as 16, shuffle as false)
        eval_loader = DataLoader(eval_dataset, batch_size=batch_size, shuffle=False, collate_fn=data_collator)

    # Setup training device GPU / CPU
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    # Move model to local device GPU / CPU
    model.to(device)

    # Print message
    mbd.print_message(f'Start model training, total {str(epochs)} epochs')
    # Set initial value
    train_metrix_list, eval_metrix_list = [], []
    # Start epoch for training
    for epoch in range(1, epochs+1):
        # Start model training
        train_metrix = mbd.train_model_epoch(model, train_loader, optimizer, device, epochs, epoch)
        # Append to list
        train_metrix_list.append(train_metrix)
        # Check evaluation indicator
        if enable_eval and eval_loader:
            # Start model evaluation
            eval_metrix = mbd.eval_model_epoch(model, eval_loader, device, epoch)
            # Append to list
            eval_metrix_list.append(eval_metrix)
        # Save model
        mbd.save_model(model, tokenizer, train_model_dir, epoch_ver=f'e{epoch}')

    # Save train metrix to CSV file
    mbd.save_metrix(train_metrix_list, metrix_dir, f'train_metrix_{model_ver}', data_version)
    # Check evaluation indicator
    if enable_eval and eval_metrix_list:
        # Save train metrix to CSV file
        mbd.save_metrix(eval_metrix_list, metrix_dir, f'eval_metrix_{model_ver}', data_version)

# Run main function
if __name__ == "__main__":
    # Run
    train_model()