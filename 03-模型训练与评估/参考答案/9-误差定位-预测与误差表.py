# -*- coding: utf-8 -*-
"""
题目 9：误差定位与报告 —— 预测与误差表

数据：资源包/房价/house_holdout.csv，100 行
运行：python 资源包/9-误差定位-预测与误差表.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os

import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor

data_dir = "资源包/房价"
output_dir = os.path.join("提交资料", "题目9")

# 填空1：数据文件的完整路径
df = pd.read_csv(os.path.join(data_dir, "house_holdout.csv"))
print("记录数：", len(df))

features = ["Year built", "Bedrooms", "Bathrooms", "Total interior livable area", "Lot"]
X = df[features]
y = df["Price"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=11)

model = DecisionTreeRegressor(max_depth=6, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# 均方根误差：和房价用同一个单位衡量偏差
rmse = np.sqrt(mean_squared_error(y_test, y_pred))  # 填空2：算出 RMSE

print("\n测试集条数：", len(y_test))
print("RMSE：%.2f 元" % rmse)

# 填空3：每条样本的绝对误差
errors = np.abs(y_pred - y_test)

res = pd.DataFrame({
    "actual": y_test.values,
    "pred": y_pred.round(2),
    "error": np.asarray(errors).round(2),
})

os.makedirs(output_dir, exist_ok=True)
error_path = os.path.join(output_dir, "errors.csv")
res.to_csv(error_path, index=False, encoding="utf-8-sig")

print("\n误差最大的 3 条：")
print(res.sort_values("error", ascending=False).head(3).to_string(index=False))
print("\n已写入", error_path)
