# -*- coding: utf-8 -*-
"""
题目 6：房源信息 —— 一次挑出所有数值列

【任务】
资源包/房源信息/houses.csv 有 200 条房源记录，共 9 个字段：
house_id、district、layout、area、floor、total_floor、age、decoration、total_price。
其中 district、layout、decoration 是文本，模型不能直接使用。要求：
    1. 用 select_dtypes() 一次挑出全部数值列
    2. 再从数值列里去掉目标列 total_price，剩下的作为特征列
    3. 打印全部列名、数值列清单、特征列清单，以及特征矩阵的形状

【填空】共 2 处。
【期望结果】数值列 5 个：area、floor、total_floor、age、total_price；
    去掉 total_price 后特征列 4 个；特征矩阵形状 (200, 4)。
"""
import pandas as pd

df = pd.read_csv("资源包/房源信息/houses.csv")

# 填空1：挑出数值类型的列
num_cols = df.select_dtypes(include="number").columns.tolist()

# 填空2：从数值列里去掉目标列
features = [c for c in num_cols if c != "total_price"]

print("全部列：", df.columns.tolist())
print("数值列：", num_cols)
print("特征列：", features)
print("特征矩阵形状：", df[features].shape)
