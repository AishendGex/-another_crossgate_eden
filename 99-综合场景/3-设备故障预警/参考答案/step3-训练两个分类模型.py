# -*- coding: utf-8 -*-
"""
场景三 第 3 步：训练决策树与随机森林

数据：提交资料/X_train.csv 等四份（由第 2 步生成）
运行：python 资源包/step3-训练两个分类模型.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

这里看两个数：准确率和召回率。
准确率是「判对的占多少」，召回率是「真要坏的设备里抓到了多少」。
维修班组关心的是后者——漏掉一台，停线损失远大于多派一次巡检。
"""
import os
import pickle

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, recall_score
from sklearn.tree import DecisionTreeClassifier

OUT_DIR = "提交资料"
BATCH_DIR = os.path.join(OUT_DIR, "预警模型")
MODEL_PATH = os.path.join(BATCH_DIR, "models.pkl")

os.makedirs(BATCH_DIR, exist_ok=True)

X_train = pd.read_csv(os.path.join(OUT_DIR, "X_train.csv"))
X_test = pd.read_csv(os.path.join(OUT_DIR, "X_test.csv"))
y_train = pd.read_csv(os.path.join(OUT_DIR, "y_train.csv"))["failure_next_day"]
y_test = pd.read_csv(os.path.join(OUT_DIR, "y_test.csv"))["failure_next_day"]

print("训练集：", X_train.shape, "测试集：", X_test.shape)

tree = DecisionTreeClassifier(max_depth=6, random_state=42)
tree.fit(X_train, y_train)

forest = RandomForestClassifier(
    n_estimators=200,               # 填空7：树的棵数
    max_depth=8,                    # 填空8：每棵树最深几层
    random_state=42,
)
forest.fit(X_train, y_train)

for name, model in (("决策树", tree), ("随机森林", forest)):
    pred = model.predict(X_test)
    print("%s：准确率 %.4f，召回率 %.4f" % (name, accuracy_score(y_test, pred), recall_score(y_test, pred)))
    print("  混淆矩阵：", confusion_matrix(y_test, pred).tolist())

# 填空3：两个模型一起存进同一个 pkl，下次不用重训
with open(MODEL_PATH, "wb") as f:
    pickle.dump({"tree": tree, "forest": forest}, f)

print("模型已保存至", MODEL_PATH)
