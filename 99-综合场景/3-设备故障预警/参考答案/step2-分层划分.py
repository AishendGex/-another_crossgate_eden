# -*- coding: utf-8 -*-
"""
场景三 第 2 步：分层划分

数据：提交资料/清洗后.csv（由第 1 步生成）
运行：python 资源包/step2-分层划分.py
填空：2 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

故障记录只占一成，随机抽可能抽出一个几乎没有故障的测试集。
分层抽样把两边的故障比例按住不动，评估结果才有意义。
"""
import os

import pandas as pd
from sklearn.model_selection import train_test_split

IN = os.path.join("提交资料", "清洗后.csv")
OUT_DIR = "提交资料"

df = pd.read_csv(IN)
print("读入清洗后：", len(df), "行")

# 填空1：送进模型的六列
features = ["vibration", "temperature", "rotate_speed", "pressure", "load", "vib_dev"]

X = df[features]
y = df["failure_next_day"]

# 填空2：划分训练集与测试集，按故障标签保持比例
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

print("训练集：%d 行，故障 %d 行（%.2f%%）" % (len(X_train), int(y_train.sum()), y_train.mean() * 100))
print("测试集：%d 行，故障 %d 行（%.2f%%）" % (len(X_test), int(y_test.sum()), y_test.mean() * 100))

X_train.to_csv(os.path.join(OUT_DIR, "X_train.csv"), index=False)
X_test.to_csv(os.path.join(OUT_DIR, "X_test.csv"), index=False)
y_train.to_frame("failure_next_day").to_csv(os.path.join(OUT_DIR, "y_train.csv"), index=False)
y_test.to_frame("failure_next_day").to_csv(os.path.join(OUT_DIR, "y_test.csv"), index=False)

print("已写入 X_train.csv、X_test.csv、y_train.csv、y_test.csv")
