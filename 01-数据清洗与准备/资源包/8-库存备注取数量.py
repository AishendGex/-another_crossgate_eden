# -*- coding: utf-8 -*-
"""
题目 8：库存备注 —— 从一句话里取出数量

【任务】
资源包/库存备注/stock.csv 是仓管填的库存备注，两列：sku 和 remark。
remark 写成「库存 12 箱」，数量夹在中文中间，没法直接相加。
要求：
    1. 用正则从 remark 里取出数量
    2. 新增一列 qty，存成整数
    3. 打印每条记录和总库存

【填空】共 1 处。
【期望结果】
    10 条全部提取成功，没有报错
    总库存 145 箱
"""
import re

import pandas as pd

df = pd.read_csv("资源包/库存备注/stock.csv")

# 填空1：从备注里取出数量
pattern = r"____"

df["qty"] = df["remark"].apply(lambda s: int(re.search(pattern, s).group()))

print(df.to_string(index=False))
print("\n条数：", len(df))
print("总库存：", df["qty"].sum(), "箱")
