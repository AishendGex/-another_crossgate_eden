# -*- coding: utf-8 -*-
"""
场景二 第 4 步：训练梯度提升模型并保存

数据：提交资料/X_train.csv、X_test.csv、y_train.csv、y_test.csv（由第 3 步生成）
运行：python 资源包/step4-训练与存盘.py
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

梯度提升和随机森林不是一回事：随机森林是一片树各看一部分数据再投票，
梯度提升是一棵树接一棵树地补上一棵的残差，所以树不用很深，多了反而过拟合。
"""
import json
import os
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

OUT_DIR = "提交资料"
BATCH_DIR = os.path.join(OUT_DIR, "8月模型")
MODEL_PATH = os.path.join(BATCH_DIR, "gbdt.pkl")
METRIC_PATH = os.path.join(BATCH_DIR, "metrics.json")

os.makedirs(BATCH_DIR, exist_ok=True)

X_train = pd.read_csv(os.path.join(OUT_DIR, "X_train.csv"))
X_test = pd.read_csv(os.path.join(OUT_DIR, "X_test.csv"))
y_train = pd.read_csv(os.path.join(OUT_DIR, "y_train.csv"))["sales"]
y_test = pd.read_csv(os.path.join(OUT_DIR, "y_test.csv"))["sales"]

print("训练集：", X_train.shape, "测试集：", X_test.shape)

model = GradientBoostingRegressor(
    n_estimators=150,               # 填空11：树的棵数
    max_depth=6,                    # 填空12：每棵树最深几层
    learning_rate=0.05,
    random_state=42,
)

model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# 填空3：算出 RMSE，单位是元
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)   # MAE：绝对误差的平均，单位同样是元

print("RMSE：%.2f 元" % rmse)
print("MAE：%.2f 元" % mae)
print("测试集日均营业额：%.2f 元" % float(y_test.mean()))

# 填空4：把模型写进文件
with open(MODEL_PATH, "wb") as f:
    pickle.dump(model, f)

with open(METRIC_PATH, "w", encoding="utf-8") as f:
    json.dump({"rmse": round(float(rmse), 2), "mae": round(float(mae), 2)}, f,
              ensure_ascii=False, indent=2)

print("模型已保存至", MODEL_PATH)
print("指标已保存至", METRIC_PATH)
