# -*- coding: utf-8 -*-
"""
题目 11：瓶盖密封检测（混淆矩阵与召回率）

数据：资源包/密封检测/predictions.csv，200 条判定记录
运行：python 资源包/11-分类评估-混淆矩阵与召回率.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os

import pandas as pd
from sklearn.metrics import confusion_matrix, recall_score

DATA_PATH = "资源包/密封检测/predictions.csv"            # 填空1：判定结果表所在的相对路径
OUT_DIR = "提交资料/题目11"
REPORT_PATH = os.path.join(OUT_DIR, "seal_report.txt")
labels = ["pass", "leak"]

df = pd.read_csv(DATA_PATH)
print("记录数：", len(df))
print("真实标签分布：")
print(df["actual"].value_counts().to_string())

y_true = df["actual"]
y_pred = df["pred"]

# 行列顺序都按 labels，后面读矩阵时不用再猜第几行对应哪一类
cm = confusion_matrix(y_true, y_pred, labels=labels)   # 填空2：算出一张「真实 × 判定」的计数表

print("\n混淆矩阵（行是真实，列是判定）：")
print(pd.DataFrame(cm, index=labels, columns=labels).to_string())

per_recall = recall_score(y_true, y_pred, labels=labels, average=None, zero_division=0)  # 填空3：算出每一类各自的召回率

print("\n各类召回率：")
for name, value in zip(labels, per_recall):
    print(f"  {name:<6}{value:.2%}")

leak_index = labels.index("leak")
pass_index = labels.index("pass")
leak_recall = float(per_recall[leak_index])
missed = int(cm[leak_index][pass_index])

print(f"\n漏气被判成合格：{missed} 个")
print(f"漏气召回率：{leak_recall:.2%}")

os.makedirs(OUT_DIR, exist_ok=True)
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write(f"记录数：{len(df)}\n")
    f.write(f"漏气召回率：{leak_recall:.2%}\n")
    f.write(f"漏气被判成合格：{missed} 个\n")
print(f"\n报告已写入 {REPORT_PATH}")
