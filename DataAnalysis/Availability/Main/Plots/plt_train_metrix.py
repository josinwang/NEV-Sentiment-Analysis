import pandas as pd
import matplotlib.pyplot as plt

df_train = pd.read_csv(r'../../Data/Metrix/eval_metrix_bert_v2.csv', encoding='utf-8-sig')
df_eval = pd.read_csv(r'../../Data/Metrix/eval_metrix_macbert_v2.csv', encoding='utf-8-sig')

plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False    # 解决负号显示问题

plt.figure(figsize=(9, 5))

plt.plot(df_train["epoch"], df_train["f1_valid"], marker='o', label="F1-BERT Base")
plt.plot(df_eval["epoch"], df_eval["f1_valid"], marker='o', label="F1-MacBERT")

# plt.title("Model F1 Score over Epochs")
plt.xlabel("训练轮次")
plt.ylabel("有效评论F1值")

plt.xticks(df_train["epoch"])

plt.ylim(0.75, 0.9)  # 可根据你的数据调整

plt.grid(True, linestyle='--', alpha=0.5)
plt.legend()

plt.show()

