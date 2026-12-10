# -*- coding: utf-8 -*-
"""
场景二 第 5 步：线性回归对照与选型

数据：提交资料/8月模型/gbdt.pkl、X_train.csv 等（由第 4 步生成）
运行：python 资源包/step5-线性回归对照.py
填空：5 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

梯度提升给不出「某一列涨一单位、营业额跟着涨多少」这样的句子，
线性回归能，所以两个都算一遍，再按 R² 定用哪个。
"""
import json
import os
import pickle

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

OUT_DIR = "提交资料"
BATCH_DIR = os.path.join(OUT_DIR, "8月模型")
MODEL_PATH = os.path.join(BATCH_DIR, "gbdt.pkl")
REPORT_PATH = os.path.join(BATCH_DIR, "model_compare.json")

X_train = pd.read_csv(os.path.join(OUT_DIR, "X_train.csv"))
X_test = pd.read_csv(os.path.join(OUT_DIR, "X_test.csv"))
y_train = pd.read_csv(os.path.join(OUT_DIR, "y_train.csv"))["sales"]
y_test = pd.read_csv(os.path.join(OUT_DIR, "y_test.csv"))["sales"]

with open(MODEL_PATH, "rb") as f:
    gbdt = pickle.load(f)

tree_pred = gbdt.predict(X_test)
tree_mse = mean_squared_error(y_test, tree_pred)
tree_r2 = r2_score(y_test, tree_pred)

linear = LinearRegression()
linear.fit(X_train, y_train)
linear_pred = linear.predict(X_test)

# 填空1：线性回归在测试集上的均方误差
linear_mse = mean_squared_error(y_test, linear_pred)

# 填空2：用测试集算线性回归的 R²
linear_r2 = r2_score(y_test, linear_pred)

print("梯度提升：MSE %.2f   R² %.4f" % (tree_mse, tree_r2))
print("线性回归：MSE %.2f   R² %.4f" % (linear_mse, linear_r2))

# 填空3：哪个模型的 R² 更高
if tree_r2 > linear_r2:
    best = "梯度提升"
else:
    best = "线性回归"

print("采用：", best)

coef = dict(zip(X_train.columns, linear.coef_))
# 填空4：系数从大到小排序
coef_sorted = sorted(coef.items(), key=lambda x: x[1], reverse=True)

print("线性回归系数（降序）：")
for name, value in coef_sorted:
    print("  %-12s %+.2f" % (name, value))

report = {
    "chosen_model": best,
    "gradient_boosting": {"mse": round(float(tree_mse), 2), "r2": round(float(tree_r2), 4)},
    "linear": {"mse": round(float(linear_mse), 2), "r2": round(float(linear_r2), 4)},
    "coefficients": {name: round(float(value), 2) for name, value in coef_sorted},
}

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    # 填空5：把报告写成 JSON 文件
    json.dump(report, f, ensure_ascii=False, indent=2)

print("已写入", REPORT_PATH)
