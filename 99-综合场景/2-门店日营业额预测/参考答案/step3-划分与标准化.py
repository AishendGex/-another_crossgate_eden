# -*- coding: utf-8 -*-
"""
场景二 第 3 步：划分数据集与标准化

数据：提交资料/清洗后.csv（由第 2 步生成）
运行：python 资源包/step3-划分与标准化.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

这里不能像处理照片那样随机抽，因为每一天的营业额都和前一天连着。
划分方式是按时间切：前 80% 的日子做训练，最后 20% 做测试。
"""
import os

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

IN = os.path.join("提交资料", "清洗后.csv")
OUT_DIR = "提交资料"

df = pd.read_csv(IN, parse_dates=["date"])
print("读入清洗后：", len(df), "行")

# 填空1：送进模型的七列
features = ["temp_max", "temp_min", "temp_range", "is_rain", "promo", "holiday", "weekend"]

X = df[features]
y = df["sales"]

# 填空2：按时间顺序切分训练集与测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

n_train = len(X_train)
train_dates = df["date"].iloc[:n_train]
test_dates = df["date"].iloc[n_train:]

print("训练集：", n_train, "行，", train_dates.min().date(), "~", train_dates.max().date())
print("测试集：", len(X_test), "行，", test_dates.min().date(), "~", test_dates.max().date())
print("训练集最后一天早于测试集第一天：", bool(train_dates.max() < test_dates.min()))

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)

# 填空3：把测试集转换到训练集的尺度
X_test = scaler.transform(X_test)

print("训练集第一列（最高气温）均值：", round(float(X_train[:, 0].mean()), 6))
print("测试集第一列（最高气温）均值：", round(float(X_test[:, 0].mean()), 6))

pd.DataFrame(X_train, columns=features).to_csv(os.path.join(OUT_DIR, "X_train.csv"), index=False)
pd.DataFrame(X_test, columns=features).to_csv(os.path.join(OUT_DIR, "X_test.csv"), index=False)
y_train.to_frame("sales").to_csv(os.path.join(OUT_DIR, "y_train.csv"), index=False)
y_test.to_frame("sales").to_csv(os.path.join(OUT_DIR, "y_test.csv"), index=False)

print("已写入 X_train.csv、X_test.csv、y_train.csv、y_test.csv")
