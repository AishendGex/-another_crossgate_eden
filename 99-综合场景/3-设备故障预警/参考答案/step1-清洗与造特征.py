# -*- coding: utf-8 -*-
"""
场景三 第 1 步：清洗与造特征

数据：资源包/传感器.csv（1202 行，8 列）
运行：python 资源包/step1-清洗与造特征.py
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

两件事：把传感器重传造成的重复行删掉、把漏采的振动值补上，
再算一列「这台设备今天离它自己的常态有多远」。
"""
import os

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer

DATA_DIR = "资源包"
OUT_DIR = "提交资料"
OUT = os.path.join(OUT_DIR, "清洗后.csv")

os.makedirs(OUT_DIR, exist_ok=True)

# 填空1：读入传感器数据
df = pd.read_csv(os.path.join(DATA_DIR, "传感器.csv"))

print("读入：", len(df), "行")
print("设备：", sorted(df["device_id"].unique()))
print("故障标记为 1 的记录：", int(df["failure_next_day"].sum()), "行")

# 填空2：去掉传感器重传的重复行
df = df.drop_duplicates()

print("去重后：", len(df), "行")

# 填空3：振动有漏采，用中位数补
imputer = SimpleImputer(strategy="median")
df["vibration"] = imputer.fit_transform(df[["vibration"]])

print("填补用的中位数：", round(float(imputer.statistics_[0]), 2))

# 填空4：造一列振动偏离
df["vib_dev"] = np.abs(df["vibration"] - df["vibration"].mean())

print("振动偏离范围：", round(df["vib_dev"].min(), 2), "~", round(df["vib_dev"].max(), 2))

df.to_csv(OUT, index=False, encoding="utf-8-sig")
print("已写入", OUT)
