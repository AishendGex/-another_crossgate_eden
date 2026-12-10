# -*- coding: utf-8 -*-
"""
题目 10：房价数据 —— 转数字、造密度列、存档划分

【任务】
资源包/房价/house_clean.csv 是 2026 年 8 月归档的二手房成交明细，200 行 8 列。
面积列写成 "1541 sqft" 这样的文本，模型读不了；
卧室密度、卫浴密度这两列对预测有用，表里却没有。
要求：
    1. 月份提成顶部一个变量，打印和输出文件名都引用它，不写死 8
    2. 面积列取出其中的数字，转成整数
    3. 造两列密度：Bedroom ratio、Bathroom ratio，都等于「数量 ÷ 室内面积」，保留 4 位小数
    4. 9 个特征列写成列表，原始列在前、派生列在后
    5. 先按 8:2 划分，再只在训练集上标准化，随机种子 42
    6. 两份结果写成 train_m8.csv 与 test_m8.csv，落在 提交资料/划分后/

【填空】共 4 处。
【期望结果】
    记录数 200，字段 8 个
    面积列转换后是 1541 这样的整数
    特征数 9
    训练集 160 条，测试集 40 条
    总价范围 211000 ~ 1695000 元
    提交资料/划分后/train_m8.csv    161 行含表头，10 列
    提交资料/划分后/test_m8.csv     41 行含表头，10 列
"""
import os
import re

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

output_dir = os.path.join("提交资料", "划分后")

# 填空1：本次处理哪个月归档的房源
# 打印和输出文件名都引用它，不写死月份
report_month = 8

# 读入房价明细
df = pd.read_csv("资源包/房价/house_clean.csv")

print("记录数：", len(df))
print("字段：", list(df.columns))
print(df.head(3).to_string(index=False))
print("本次处理：2026 年", report_month, "月归档房源")

# 面积列是「数字 + 单位」的文本，例如 "1541 sqft"，先取出其中的数字
def to_number(value):
    match = re.search(r'\d+', str(value))
    return int(match.group())

df["Total interior livable area"] = df["Total interior livable area"].apply(to_number)

df["Bedroom ratio"] = (df["Bedrooms"] / df["Total interior livable area"]).round(4)
df["Bathroom ratio"] = (df["Bathrooms"] / df["Total interior livable area"]).round(4)

# 填空2：参与建模的 9 个特征列
features = ["Year built", "Bedrooms", "Bathrooms", "Total interior livable area", "Lot", "Price per sqft", "Age", "Bedroom ratio", "Bathroom ratio"]

X = df[features]
y = df["Price"]

test_size = 0.2
random_state = 42

# 填空3：把数据切成训练集与测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
# 填空4：把测试集转换到训练集的尺度
X_test = scaler.transform(X_test)

print(f"\n训练集 {len(X_train)} 条，测试集 {len(X_test)} 条")
print("特征数：", X_train.shape[1])
print("总价范围（元）：", int(df["Price"].min()), "~", int(df["Price"].max()))

# 划好的两份数据按月归档，供后续训练使用
os.makedirs(output_dir, exist_ok=True)

train_path = os.path.join(output_dir, f"train_m{report_month}.csv")
test_path = os.path.join(output_dir, f"test_m{report_month}.csv")

train_out = pd.DataFrame(X_train, columns=features)
train_out["Price"] = y_train.values
train_out.to_csv(train_path, index=False, encoding="utf-8-sig")

test_out = pd.DataFrame(X_test, columns=features)
test_out["Price"] = y_test.values
test_out.to_csv(test_path, index=False, encoding="utf-8-sig")

print("已写入", train_path, "和", test_path)
