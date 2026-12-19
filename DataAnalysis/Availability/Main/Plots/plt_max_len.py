import com_model_bert as cmb
import pandas as pd

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns

# Model parameters
model_ver = 'macbert'
pre_model_dir = r'../../Model/chinese-macbert-base'
train_model_dir = r'..\..\Model\chinese-macbert-base-ft-v2'

# Data parameters
data_folder = r'..\..\Data\Train'
data_version = 'v2'

# Training parameters
max_len = 256                       # 192 / 256， 85%:164, 98%:214, 99%:270
batch_size = 16                     # 16 / 32
epochs = 5
learning_rate = 2e-5

# Load Bert model tokenizer, classification model and optimizer
model, tokenizer, optimizer, data_collator = cmb.build_model(pre_model_dir, num_labels=2, learning_rate=learning_rate)

# Get training data from local CSV file
df_train_data, train_texts, train_labels = cmb.load_train_data(data_folder, 'train_data', data_version)

# Get evaluation data from local CSV file
df_eval_data, eval_texts, eval_labels = cmb.load_train_data(data_folder, 'eval_data', data_version)

train_texts.extend(eval_texts)

print(len(train_texts))

print(train_texts[0:5])

lengths = [
    len(tokenizer.encode(text, add_special_tokens=True))
    for text in train_texts
]

pd.Series(lengths).describe(percentiles=[0.5, 0.9, 0.95, 0.99])

lengths_series = pd.Series(lengths)

plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False    # 解决负号显示问题

# 3. 设置分桶（bin）
bins = list(range(0, max(lengths_series) + 20, 20))

plt.figure(figsize=(10, 5))

# 4. 画柱状图（直方图）
plt.hist(lengths_series, bins=bins, edgecolor='black')

plt.xlabel("词元长度")
plt.ylabel("样本数量")

plt.axvline(lengths_series.quantile(0.9), color='red', linestyle='--', label='90% 样本数')
plt.axvline(lengths_series.quantile(0.95), color='orange', linestyle='--', label='95% 样本数')
plt.axvline(256, color='green', linestyle='-', linewidth=2, label='最大序列长度=256')

plt.legend()
plt.show()

plt.figure(figsize=(10, 5))

sns.histplot(lengths_series, bins=50, kde=True)

plt.axvline(lengths_series.quantile(0.9), color='red', linestyle='--', label='90% 样本数')
plt.axvline(lengths_series.quantile(0.95), color='orange', linestyle='--', label='95% 样本数')
plt.axvline(256, color='green', linestyle='-', linewidth=2, label='最大序列长度=256')

plt.xlabel("词元长度")
plt.ylabel("样本数量")
plt.legend()
plt.show()