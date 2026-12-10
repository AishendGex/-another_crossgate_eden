# -*- coding: utf-8 -*-
"""
场景二 第 1 步：按月筛出建模窗口

数据：资源包/门店流水.csv（730 天，8 列）
运行：python 资源包/step1-按月筛流水.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

门店 2025 年 3 月翻修过一次，翻修前的流水与现在的经营状况不可比，
所以每次建模只取「当年 1 月到本月」这一段，更早的记录留在原表里不动。
"""
import os

import pandas as pd

DATA = "资源包/门店流水.csv"
OUT_DIR = "提交资料"
OUT = os.path.join(OUT_DIR, "建模窗口.csv")

YEAR = 2026
MONTH = 8  # 填空1：建模截止到几月

os.makedirs(OUT_DIR, exist_ok=True)

# 填空2：读入流水表，date 列按日期读
df = pd.read_csv(DATA, parse_dates=["date"])

print("全表行数：", len(df))
print("原表日期：", df["date"].min().date(), "~", df["date"].max().date())

sub = df[(df["date"].dt.year == YEAR) & (df["date"].dt.month <= MONTH)].copy()

print("建模窗口：", sub["date"].min().date(), "~", sub["date"].max().date(), "，共", len(sub), "行")

# 填空3：把建模窗口另存成文件
sub.to_csv(OUT, index=False, encoding="utf-8-sig")

print("已写入", OUT)
