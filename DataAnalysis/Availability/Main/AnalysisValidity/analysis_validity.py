# Import packages
import torch
from torch.utils.data import DataLoader
from pathlib import Path
# Import local packages
import analysis_validity_def as avd
import CarComments.DataBase.Python.imp_db_def as dbd
import CarComments.DataAnalysis.Availability.Main.TrainModel.com_model_bert as mbd

# ================================================================
# Input parameters with default value
# ================================================================

# Default directory
model_dir = r'..\..\Model\chinese-macbert-base-ft'
sql_sel_dir = r'..\SQL\select_eval_data.sql'
sql_set_dir = r'..\SQL\update_lab_datasets.sql'
sql_val_dir = r'..\SQL\insert_lab_comments_val.sql'
out_dir = r'../../Data/Eval'

# Log parameter
log = True
log_dir = r'..\..\Logs'

# Default parameters
max_len = 256                       # 192 / 256， 85%:164, 98%:214, 99%:270
batch_size = 16                     # 16 / 32
epoch_size = 1000

# ================================================================
# Main process: Train Data -> Build Model -> Train Model -> Save
# ================================================================

# Def for main
def analysis_validity():

    # Check log and activate
    if log: avd.start_log(log_dir)

    # Get complete model path
    cur_path = Path(__file__).resolve().parent
    model_path = (cur_path / model_dir).resolve()
    # Load train model, tokenizer and collator
    model, tokenizer, data_collator = mbd.load_model(model_path)

    # Setup training device GPU / CPU
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    # Move model to local device GPU / CPU
    model.to(device)

    # Connect to DuckDB
    db_connect = dbd.connect_db(console=False)
    # Get datasets
    df_datasets, texts = avd.load_datasets(sql_sel_dir, db_connect)

    # Start iterative batches run
    for epoch, df_epoch, epoch_texts in avd.iter_epochs(df_datasets, texts, epoch_size):

        # Prepare empty labels
        epoch_labels = [0] * len(epoch_texts)
        # Create dataset class with text and labels
        epoch_data = mbd.SingleLabelDataset(epoch_texts, epoch_labels, tokenizer, max_len=max_len)
        # Create dataloader objects (batch_size as 16, shuffle as false)
        epoch_loader = DataLoader(epoch_data, batch_size=batch_size, shuffle=False, collate_fn=data_collator)

        # Start model evaluation
        predict_metrix = mbd.predict_model_epoch(model, epoch_loader, device, epoch)

        # Add labels to DF object
        df_epoch['labels'] = predict_metrix['preds']
        df_epoch['probs_valid'] = predict_metrix['probs_valid']

        # Save to DB and CSV
        avd.save_to_db(df_epoch, sql_set_dir, sql_val_dir, db_connect)
        avd.save_to_csv(df_epoch, out_dir)

        # Execute check point
        db_connect.execute('CHECKPOINT')

    # Close DB
    db_connect.close()

# Run main function
if __name__ == "__main__":
    # Run
    analysis_validity()