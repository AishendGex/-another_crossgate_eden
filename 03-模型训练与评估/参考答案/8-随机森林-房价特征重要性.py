# -*- coding: utf-8 -*-
"""
题目 8：随机森林与特征重要性 —— 房价五个字段谁最要紧

数据：资源包/房价/house_rf.csv，150 行
运行：python 资源包/8-随机森林-房价特征重要性.py
填空：5 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

data_dir = Path("资源包/房价")

# 填空1：数据文件的完整路径
df = pd.read_csv(data_dir / "house_rf.csv")
print("记录数：", len(df))

features = ["Year built", "Bedrooms", "Bathrooms", "Total interior livable area", "Lot"]  # 填空2：送进模型的五列
X = df[features]
y = df["Price"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=2026)
print(f"训练集 {len(X_train)} 条，测试集 {len(X_test)} 条")

# 填空3：树的棵数
n_estimators = 150
max_depth = 12  # 填空4：单棵树最深几层
random_state = 42

model = RandomForestRegressor(
    n_estimators=n_estimators,
    max_depth=max_depth,
    random_state=random_state,
)
model.fit(X_train, y_train)

print("\n测试集 R²：%.4f" % model.score(X_test, y_test))

# 每个特征的重要性，键是列名、值是重要性
feature_importance = dict(zip(features, model.feature_importances_))

# 填空5：按重要性从大到小排序
sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)

print("\n特征重要性排序：")
for name, score in sorted_features:
    print("  %-32s %.4f" % (name, score))
