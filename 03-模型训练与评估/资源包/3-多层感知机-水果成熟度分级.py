# -*- coding: utf-8 -*-
"""
题目 3：水果成熟度分级（多层感知机，三分类）

数据：资源包/水果成熟度/，unripe、ripe、overripe 各 10 张
运行：python 资源包/3-多层感知机-水果成熟度分级.py
填空：8 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os
import random
import shutil

import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Rescaling, Flatten, Dense

DATA_DIR = "资源包/水果成熟度"
OUT_DIR = "提交资料/题目3"
TRAIN_DIR = os.path.join(OUT_DIR, "train")
TEST_DIR = os.path.join(OUT_DIR, "test")
MODEL_PATH = os.path.join(OUT_DIR, "mlp_3class.h5")
ACC_PATH = os.path.join(OUT_DIR, "accuracy.txt")
TRAIN_RATIO = 0.8
IMG_SIZE = 64
BATCH_SIZE = 8
EPOCHS = 20
SEED = 42

random.seed(SEED)
tf.random.set_seed(SEED)

# ---------- 第 1 步：按类别划分训练集和测试集 ----------
class_names = sorted([d for d in os.listdir(DATA_DIR) if os.path.isdir(os.path.join(DATA_DIR, d))])
print("类别顺序：", class_names)

for output_dir in (TRAIN_DIR, TEST_DIR):
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

total_train = 0
total_test = 0

for name in class_names:
    class_dir = os.path.join(DATA_DIR, name)
    files = sorted([f for f in os.listdir(class_dir) if os.path.isfile(os.path.join(class_dir, f))])
    random.shuffle(files)

    num_train = int(len(files) * ____)          # 填空1：训练集占多少比例
    train_files = files[:num_train]
    test_files = files[num_train:]

    for part, part_files in (("train", train_files), ("test", test_files)):
        out_dir = os.path.join(OUT_DIR, part, name)
        os.makedirs(out_dir, exist_ok=True)
        for file_name in part_files:
            shutil.copy2(os.path.join(class_dir, file_name), os.path.join(out_dir, file_name))

    total_train += len(train_files)
    total_test += len(test_files)
    print(f"{name}：源数据 {len(files)} 张，训练集 {len(train_files)} 张，测试集 {len(test_files)} 张")

print(f"划分完成：训练集 {total_train} 张，测试集 {total_test} 张")

# ---------- 第 2 步：读入训练集 ----------
train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    image_size=____,                   # 填空2：MLP 要把图压到 64x64，控制输入维度
    batch_size=BATCH_SIZE,
    label_mode="categorical",          # 三个类别，标签用 one-hot
    class_names=class_names,           # 固定类别顺序，编号才不会错位
    shuffle=True,
    seed=SEED,
)

print(f"训练集 {total_train} 张，批次数 {len(train_ds)}")
for images, labels in train_ds.take(1):
    print(f"一个批次：images {tuple(images.shape)}，labels {tuple(labels.shape)}")

# ---------- 第 3 步：搭多层感知机 ----------
# 创建一个 Sequential 模型：先归一化、再展平，接两层隐藏层，最后接输出层
model = Sequential()
# 1 归一化
model.add(Rescaling(1.0 / 255, input_shape=____))   # 填空3：输入张量的形状
# 2 展平
model.add(Flatten())
# 3 隐藏层
model.add(Dense(____, activation="relu"))           # 填空4：第一层隐藏层单元数
# 4 隐藏层
model.add(Dense(128, activation="relu"))
# 5 输出层
model.add(Dense(3, activation=____))                # 填空5：三分类用什么激活

# 编译模型，并打印 summary 结构图
model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
model.summary()

history = model.fit(train_ds, epochs=EPOCHS)

os.makedirs(OUT_DIR, exist_ok=True)
model.save(____)                                   # 填空6：模型存到哪
print(f"模型已保存至 {MODEL_PATH}")

# ---------- 第 4 步：加载模型，测准确率 ----------
test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    class_names=class_names,
    shuffle=False,
)

model = tf.keras.models.load_model(____)      # 填空7：模型文件在哪
loss, acc = model.evaluate(test_ds, verbose=0)

preds = model.predict(test_ds, verbose=0)
pred_ids = np.argmax(preds, axis=1)
true_ids = np.concatenate([y.numpy().argmax(axis=1) for _, y in test_ds])

for i, name in enumerate(class_names):
    in_class = true_ids == i
    right = int((pred_ids[in_class] == i).sum())
    print(f"{name}：{int(in_class.sum())} 张，正确 {right} 张")

print(f"测试集 {len(true_ids)} 张，正确 {int((pred_ids == true_ids).sum())} 张")
print(f"测试集准确率：{acc:.2%}")

with open(ACC_PATH, "w", encoding="utf-8") as f:
    ____                                      # 填空8：把准确率写进文件
print(f"准确率已写入 {ACC_PATH}")
