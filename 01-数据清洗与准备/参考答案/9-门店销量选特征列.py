# -*- coding: utf-8 -*-
"""
题目 9：门店销量 —— 挑出能进模型的那几列

【任务】
资源包/门店销量/store_sales.csv 是 6 家门店连续 5 天的销售记录，30 行 5 列。
store_id 是门店编号，存的是 S01 这种文本；sales 是要预测的销量。
要求：
    1. 从 5 列里挑出 3 个能进模型的特征列
    2. 打印全部列名、特征列、特征矩阵形状
    3. 用挑出的特征拼出 X，用 sales 拼出 y

【填空】共 1 处。
【期望结果】
    特征 3 个：customers、promo、weekend
    X 形状 (30, 3)
    销量范围 251 ~ 1224
"""
import pandas as pd

df = pd.read_csv("资源包/门店销量/store_sales.csv")

print("全部列：", df.columns.tolist())

# 填空1：能进模型的三列
features = ["customers", "promo", "weekend"]

X = df[features]
y = df["sales"]

print("特征列：", features)
print("特征矩阵形状：", X.shape)
print("销量范围：", int(y.min()), "~", int(y.max()))
