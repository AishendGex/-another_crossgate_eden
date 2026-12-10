# -*- coding: utf-8 -*-
"""
题目 7：社区团购订单 —— 去掉重复录入的结算行

【任务】
资源包/团购订单/orders_raw.csv 是三个自提点 8 月 1 日的订单导出表，共 30 行。
两个录入员同时补录，有 6 行被原样抄了两遍；同一个订单号也可能对应两件不同商品。
要求：
    1. 读入原始导出表
    2. 数出完全重复的行，把它们去掉
    3. 打印去重前后的行数、结算总额，以及各点的结算金额
    4. 把去重后的表存成 提交资料/题目7/orders_clean.csv

【填空】共 2 处。
【期望结果】
    原始 30 行 → 去重后 24 行，删掉 6 行
    去重前结算总额 1474 元 → 去重后 1075 元
    阳光花园 317 元、幸福里 335 元、翠湖苑 423 元，每点各 8 行
"""
import os

import pandas as pd

OUT_DIR = "提交资料/题目7"

# ---------- 第 1 步：读入原始导出表 ----------
# 填空1：读入订单导出表，路径用相对路径
df = pd.read_csv("资源包/团购订单/orders_raw.csv")

print("原始行数：", len(df))
print("去重前结算总额：", int(df["amount"].sum()))

# ---------- 第 2 步：数出完全重复的行 ----------
# 所有列都一样的行才会被算成重复；只要有一列不同，就是另一条记录
dup_rows = df.duplicated().sum()
print("完全重复的行：", dup_rows, "行")

# 填空2：把完全重复的行去掉，结果仍存回 df
df = df.drop_duplicates()

print("去重后行数：", len(df))
print("去重后结算总额：", int(df["amount"].sum()))

# ---------- 第 3 步：各点结算金额 ----------
print("\n各点结算：")
for point, part in df.groupby("point"):
    print("  {}：{} 行，{} 元".format(point, len(part), int(part["amount"].sum())))

# 一单可以有多件商品，按订单号去重会把同单的其他商品一起丢掉
print("\n订单号数量：", df["order_id"].nunique())
by_order = df.drop_duplicates(subset="order_id")
print("若按订单号去重，只剩 {} 行，结算总额变成 {} 元，会漏掉商品".format(
    len(by_order), int(by_order["amount"].sum())))

# ---------- 第 4 步：存出去重后的表 ----------
os.makedirs(OUT_DIR, exist_ok=True)
out_path = os.path.join(OUT_DIR, "orders_clean.csv")
df.to_csv(out_path, index=False, encoding="utf-8-sig")
print("\n已写入", out_path)
