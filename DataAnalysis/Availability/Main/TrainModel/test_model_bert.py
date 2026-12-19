from operator import index
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import com_model_bert as mbd

# Model evaluation
model_dir = r'../../Model/chinese-macbert-base-ft-v2/e3'  # Using saved model


model = AutoModelForSequenceClassification.from_pretrained(model_dir)       # Setup model with saved
tokenizer = AutoTokenizer.from_pretrained(model_dir)                        # Load tokenizer
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')       # Fill device CPU or GPU

# Input testing text data
text = "标题:粉丝连麦:女朋友坐了别人的小米YU7嫌弃我的破旧凯美瑞,该咋办?\n标签:凯美瑞,新能源汽车,小米YU7,汽车\n评论:今天嫌弃凯美瑞,明天嫌弃yu7。对自己好点,换个不嫌弃自己所有东西的人吧。"

# Run model to predict labels
probs, pred = mbd.predict_label(
    text,
    model,
    tokenizer,
    device,
    max_len=192,
)

# Output predict labels
print(probs, pred)