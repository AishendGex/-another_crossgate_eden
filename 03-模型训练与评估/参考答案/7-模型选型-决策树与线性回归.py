# -*- coding: utf-8 -*-
"""
题目 7：两个模型比一比 —— 决策树与线性回归

数据：资源包/房价/house_sample.csv，120 行
运行：python 资源包/7-模型选型-决策树与线性回归.py
填空：7 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor

data_dir = "资源包/房价"

# 填空1：读入房源样本
df = pd.read_csv(os.path.join(data_dir, "house_sample.csv"))
print("记录数：", len(df))

features = ["Year built", "Bedrooms", "Bathrooms", "Total interior livable area", "Lot"]
X = df[features]
y = df["Price"]  # 填空2：成交价这一列

# 留出四分之一的样本做测试，随机种子固定 7
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=7)  # 填空3：留出多少做测试
print(f"训练集 {len(X_train)} 条，测试集 {len(X_test)} 条")

# 方案一：决策树，按面积等条件把房源切成若干档
# 填空4：限制决策树的深度
tree_model = DecisionTreeRegressor(max_depth=6, random_state=42)
tree_model.fit(X_train, y_train)
tree_pred = tree_model.predict(X_test)

# 方案二：线性回归，没有可调的复杂度参数，直接拟合
linear_model = LinearRegression()
linear_model.fit(X_train, y_train)
linear_pred = linear_model.predict(X_test)

# 填空5：线性回归的均方误差
linear_mse = mean_squared_error(y_test, linear_pred)
tree_mse = mean_squared_error(y_test, tree_pred)

# 两个模型各算一次 R²，变量名把「谁的 R²」写清楚，后面才好比
tree_r2 = r2_score(y_test, tree_pred)  # 填空6：决策树的 R²
linear_r2 = r2_score(y_test, linear_pred)

print("\n决策树　　MSE：%.2f　R²：%.4f" % (tree_mse, tree_r2))
print("线性回归　MSE：%.2f　R²：%.4f" % (linear_mse, linear_r2))

# 线性回归的系数可以直接读：该列每多一个单位，总价大约变化多少元
print("\n线性回归系数（每多一个单位，总价变化多少元）：")
for name, coef in zip(features, linear_model.coef_):
    print("  %-32s %10.2f" % (name, coef))

# 填空7：哪个模型的 R² 更高
if tree_r2 > linear_r2:
    best = "决策树"
else:
    best = "线性回归"

print("\nR² 更高的模型：", best)
print("两个模型都训练完，最终采用：", best)
