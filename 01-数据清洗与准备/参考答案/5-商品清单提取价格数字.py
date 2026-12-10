# -*- coding: utf-8 -*-
"""
题目 5：商品清单 —— 用正则表达式从价格文本里取出数字

【任务】
资源包/商品清单/goods.csv 有 120 行商品记录，price 列存的是带货币符号的文本，
写法并不统一：¥ 899.00、¥1899.00、￥ 45.50、 259.00 元、￥899.0、1899.00 这些写法都有，
有的带空格、有的不带，小数位数也不一致。要求：
    1. 用 re.search() 取出每行价格里的数字，包含小数部分
    2. 结果写入新列 price_num，类型为浮点数
    3. 打印前 5 行的 price 与 price_num，再打印解析失败条数、均价、最低价、最高价

【填空】共 2 处。
【期望结果】新增 price_num 列，120 行全部解析成功（失败 0 条）；
    均价 363.01，最低 19.9，最高 1899.0。
"""
import re

import pandas as pd

df = pd.read_csv("资源包/商品清单/goods.csv")


def to_number(text):
    # 填空1：从价格文本里取出数字
    m = re.search(r"\d+\.?\d*", str(text))
    return float(m.group()) if m else None


# 填空2：用 to_number 算出每行价格
df["price_num"] = df["price"].apply(to_number)

print(df[["price", "price_num"]].head())
print("解析失败：", df["price_num"].isna().sum(), "条")
print("均价：", round(df["price_num"].mean(), 2))
print("最低：", df["price_num"].min(), "　最高：", df["price_num"].max())
