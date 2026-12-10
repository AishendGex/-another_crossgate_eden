# -*- coding: utf-8 -*-
"""
场景二 第 2 步：清洗与造特征

数据：提交资料/建模窗口.csv（由第 1 步生成）
运行：python 资源包/step2-清洗与造特征.py
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

三件事：把重复录入的日子删掉、把漏记的最低气温补上、
把「雨天」和「温差」这两列算出来。
"""
import os
import re

import pandas as pd
from sklearn.impute import SimpleImputer

IN = os.path.join("提交资料", "建模窗口.csv")
OUT = os.path.join("提交资料", "清洗后.csv")

df = pd.read_csv(IN, parse_dates=["date"])
print("读入建模窗口：", len(df), "行")

# 填空1：去掉交接时重复录入的记录
df = df.drop_duplicates()

print("去重后：", len(df), "行")

# 填空2：最低气温的漏记用中位数补
imputer = SimpleImputer(strategy="median")
df["temp_min"] = imputer.fit_transform(df[["temp_min"]])

print("填补后仍为空：", int(df["temp_min"].isna().sum()), "行")
print("填补用的中位数：", round(float(imputer.statistics_[0]), 2))

# 天气是文字，转成 0/1 才能进模型
# 填空3：天气里带雨字的记 1，其余记 0
df["is_rain"] = df["weather"].apply(lambda w: 1 if re.search(r"雨", w) else 0)

# 填空4：造一列当天的温差
df["temp_range"] = df["temp_max"] - df["temp_min"]

# 周末单独一列：周六周日为 1
df["weekend"] = (df["date"].dt.dayofweek >= 5).astype(int)

print("雨天：", int(df["is_rain"].sum()), "天")
print("周末：", int(df["weekend"].sum()), "天")
print("温差范围：", round(df["temp_range"].min(), 1), "~", round(df["temp_range"].max(), 1))

df.to_csv(OUT, index=False, encoding="utf-8-sig")
print("已写入", OUT)
print(df.head(3).to_string(index=False))
