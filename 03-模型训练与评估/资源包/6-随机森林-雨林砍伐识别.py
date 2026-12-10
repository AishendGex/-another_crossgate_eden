# -*- coding: utf-8 -*-
"""
题目 6：雨林砍伐遥感识别（随机森林，二分类）

数据：资源包/雨林遥感/，cleared、forest 各 2 张，每张切 2×2 共四条样本
运行：python 资源包/6-随机森林-雨林砍伐识别.py
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os

import numpy as np
import pandas as pd
# Pillow 随 TensorFlow 一起装好，不需要单独安装
from PIL import Image
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

DATA_DIR = ____     # 填空1：影像所在的类别目录
OUT_DIR = "提交资料/题目6"
ACC_PATH = os.path.join(OUT_DIR, "accuracy_forest.txt")
WORK_SIZE = 128      # 原图先缩到 128×128，再切块
TILE_GRID = 2        # 每张图切 2×2，四条样本
TEST_SIZE = 0.25
SEED = 42

# ---------- 第 1 步：逐张读图，切块后量五个色彩指标 ----------
class_names = sorted([d for d in os.listdir(DATA_DIR) if os.path.isdir(os.path.join(DATA_DIR, d))])
print("类别顺序：", class_names)

records = []
step = WORK_SIZE // TILE_GRID

for label, name in enumerate(class_names):
    class_dir = os.path.join(DATA_DIR, name)
    files = sorted([f for f in os.listdir(class_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))])
    for file_name in files:
        img = Image.open(os.path.join(class_dir, file_name)).convert("RGB")
        img = img.resize((WORK_SIZE, WORK_SIZE))
        arr = np.asarray(img, dtype="float32") / 255.0
        # 一景影像分四个地块，每个地块单独算一条样本
        for row in range(TILE_GRID):
            for col in range(TILE_GRID):
                tile = arr[row * step:(row + 1) * step, col * step:(col + 1) * step]
                mean_r = float(tile[:, :, 0].mean())
                mean_g = float(tile[:, :, 1].mean())
                mean_b = float(tile[:, :, 2].mean())
                # 绿通道同时高过红、蓝的像素占比：植被覆盖度
                green_ratio = float(((tile[:, :, 1] > tile[:, :, 0]) & (tile[:, :, 1] > tile[:, :, 2])).mean())
                records.append({
                    "sample": f"{file_name}#{row}{col}",
                    "mean_r": mean_r,
                    "mean_g": mean_g,
                    "mean_b": mean_b,
                    "green_ratio": green_ratio,
                    "brightness": float(tile.mean()),
                    "label": label,
                })

df = pd.DataFrame(records)
if df.empty:
    raise SystemExit(f"{DATA_DIR} 下没有找到图片，请先把每个类别的图放进对应子目录")
print(f"共 {len(df)} 条样本（{len(df) // (TILE_GRID * TILE_GRID)} 张图，每张切 {TILE_GRID * TILE_GRID} 块）")

for label, name in enumerate(class_names):
    part = df[df["label"] == label]
    print(f"{name}：{len(part)} 条，平均 RGB = "
          f"({part['mean_r'].mean():.3f}, {part['mean_g'].mean():.3f}, {part['mean_b'].mean():.3f})")

# ---------- 第 2 步：挑特征列，划分训练集与测试集 ----------
features = ["mean_r", "mean_g", "mean_b", "green_ratio", "brightness"]
X = df[features]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=TEST_SIZE, random_state=SEED, stratify=y
)
print(f"训练集 {len(X_train)} 条，测试集 {len(X_test)} 条")

# ---------- 第 3 步：训练随机森林 ----------
# 三个参数先各自赋值，一个参数一行，再统一传进构造函数
____ = 60                       # 填空2：树的棵数
____ = 6                        # 填空3：单棵树最深几层
random_state = SEED             # 固定随机种子，结果可复现

forest = RandomForestClassifier(
    n_estimators=n_estimators,
    max_depth=max_depth,
    random_state=random_state,
)
forest.fit(X_train, y_train)
print(f"树的棵数：{forest.get_params()['n_estimators']}")

# ---------- 第 4 步：单棵树各投一票，看差多少 ----------
y_pred = forest.predict(X_test)
acc = ____(y_test, y_pred)                   # 填空4：算出准确率

single_accs = [accuracy_score(y_test, est.predict(X_test)) for est in forest.estimators_]
print(f"单棵树准确率：最低 {min(single_accs):.2%}，最高 {max(single_accs):.2%}，"
      f"平均 {sum(single_accs) / len(single_accs):.2%}")
print(f"森林整体准确率：{acc:.2%}")

# ---------- 第 5 步：看每个指标被用掉多少 ----------
print("\n特征重要性：")
for name, score in zip(features, forest.feature_importances_):
    print(f"  {name:<14}{score:.4f}")

# ---------- 第 6 步：写结果 ----------
os.makedirs(OUT_DIR, exist_ok=True)
with open(ACC_PATH, "w", encoding="utf-8") as f:
    f.write(f"测试集准确率：{acc:.2%}\n")
print(f"准确率已写入 {ACC_PATH}")
