# -*- coding: utf-8 -*-
"""
题目 5：咖啡豆烘焙度分级（决策树，三分类）

数据：资源包/咖啡烘焙/，light、medium、dark 各 2 张，每张切 2×2 共四条样本
运行：python 资源包/5-决策树-咖啡烘焙度分级.py
填空：6 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os

import numpy as np
import pandas as pd
# Pillow 随 TensorFlow 一起装好，不需要单独安装
from PIL import Image
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

DATA_DIR = "资源包/咖啡烘焙"  # 填空1：图片所在的类别目录
OUT_DIR = "提交资料/题目5"
ACC_PATH = os.path.join(OUT_DIR, "accuracy_coffee.txt")
WORK_SIZE = 128      # 原图先缩到 128×128，再切块
TILE_GRID = 2        # 每张图切 2×2，四条样本
TEST_SIZE = 0.25
SEED = 42

# ---------- 第 1 步：逐张读图，切块后量五个颜色指标 ----------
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
        # 一张图分四个区域，每个区域单独算一条样本
        for row in range(TILE_GRID):
            for col in range(TILE_GRID):
                tile = arr[row * step:(row + 1) * step, col * step:(col + 1) * step]
                mean_r = float(tile[:, :, 0].mean())
                mean_g = float(tile[:, :, 1].mean())
                records.append({
                    "sample": f"{file_name}#{row}{col}",
                    "mean_r": mean_r,
                    "mean_g": mean_g,
                    "mean_b": float(tile[:, :, 2].mean()),
                    "brightness": float(tile.mean()),  # 填空2：这一块图的亮度
                    "rg_diff": mean_r - mean_g,  # 填空3：这一块图的红绿差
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
# 只把五个数值指标送进模型，sample 是编号、label 是答案，两列都不能当特征
features = ["mean_r", "mean_g", "mean_b", "brightness", "rg_diff"]  # 填空4：进模型的五列颜色指标
X = df[features]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=TEST_SIZE, random_state=SEED, stratify=y  # 填空5：按类别分层抽样
)
print(f"训练集 {len(X_train)} 条，测试集 {len(X_test)} 条")

# ---------- 第 3 步：训练决策树 ----------
tree = DecisionTreeClassifier(max_depth=4, random_state=SEED)  # 填空6：限制树深度的参数名
tree.fit(X_train, y_train)
print(f"最大深度限制：{tree.get_params()['max_depth']}")
print(f"实际树深：{tree.get_depth()}")
print(f"叶子节点数：{tree.get_n_leaves()}")

train_acc = accuracy_score(y_train, tree.predict(X_train))
test_acc = accuracy_score(y_test, tree.predict(X_test))
print(f"训练集准确率：{train_acc:.2%}")
print(f"测试集准确率：{test_acc:.2%}")

# ---------- 第 4 步：看每个指标被用掉多少 ----------
print("\n特征重要性：")
for name, score in zip(features, tree.feature_importances_):
    print(f"  {name:<14}{score:.4f}")

# ---------- 第 5 步：写结果 ----------
os.makedirs(OUT_DIR, exist_ok=True)
with open(ACC_PATH, "w", encoding="utf-8") as f:
    f.write(f"测试集准确率：{test_acc:.2%}\n")
print(f"准确率已写入 {ACC_PATH}")
