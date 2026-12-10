# -*- coding: utf-8 -*-
"""
题目 2：安全帽佩戴检测（二分类卷积网络）

数据：资源包/安全帽/，helmet、nohelmet 各 10 张
运行：python 资源包/2-卷积网络-安全帽佩戴检测.py
填空：11 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os
import random
import shutil

import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense

DATA_DIR = "资源包/安全帽"
OUT_DIR = "提交资料/题目2"
TRAIN_DIR = os.path.join(OUT_DIR, "train")
TEST_DIR = os.path.join(OUT_DIR, "test")
MODEL_PATH = os.path.join(OUT_DIR, "cnn_helmet.h5")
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
    image_size=(IMG_SIZE, IMG_SIZE),   # 统一缩放到 64x64
    batch_size=BATCH_SIZE,
    label_mode=____,                   # 填空2：只有两个类别，标签是 0 或 1，形状 (N, 1)
    class_names=class_names,           # 固定类别顺序，编号才不会错位
    shuffle=True,
    seed=SEED,
)

print(f"训练集 {total_train} 张，批次数 {len(train_ds)}")
for images, labels in train_ds.take(1):
    print(f"一个批次：images {tuple(images.shape)}，labels {tuple(labels.shape)}")

# ---------- 第 3 步：搭卷积网络 ----------
# 创建一个 Sequential 模型：三层卷积，每层卷积后都接一次最大池化
model = Sequential()
# 1 卷积
model.add(Conv2D(____, (3, 3), activation="relu", input_shape=(IMG_SIZE, IMG_SIZE, 3)))   # 填空3：第一层输出通道数
# 2 池化
model.add(MaxPooling2D(pool_size=(2, 2)))
# 3 卷积
model.add(Conv2D(____, (3, 3), activation="relu"))                                 # 填空4：第二层输出通道数
# 4 池化
model.add(MaxPooling2D(pool_size=(2, 2)))
# 5 卷积
model.add(Conv2D(____, (3, 3), activation="relu"))                                 # 填空5：第三层输出通道数
# 6 池化
model.add(MaxPooling2D(pool_size=(2, 2)))
# 7 展平
model.add(Flatten())
# 8 隐藏层
model.add(Dense(64, activation="relu"))
# 9 输出层
model.add(Dense(1, activation=____))                                # 填空6：二分类输出层用什么激活

# 编译模型，并打印 summary 结构图
model.compile(optimizer="adam", loss=____, metrics=["accuracy"])     # 填空7：二分类用什么损失
model.summary()

history = model.fit(train_ds, epochs=EPOCHS)

os.makedirs(OUT_DIR, exist_ok=True)
model.save(____)                                                   # 填空8：模型存到哪
print(f"模型已保存至 {MODEL_PATH}")

# ---------- 第 4 步：加载模型，测准确率 ----------
test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="binary",
    class_names=class_names,
    shuffle=False,
)

model = tf.keras.models.load_model(____)      # 填空9：模型文件在哪
loss, acc = model.evaluate(test_ds, verbose=0)

# 输出层只有一个节点，值是 0~1 的概率，默认按 0.5 分界判成 0 或 1
probs = model.predict(test_ds, verbose=0).ravel()
pred_ids = (probs > ____).astype(int)         # 填空10：概率大于多少判成 1
true_ids = np.concatenate([y.numpy().ravel() for _, y in test_ds]).astype(int)

for i, name in enumerate(class_names):
    in_class = true_ids == i
    right = int((pred_ids[in_class] == i).sum())
    print(f"{name}：{int(in_class.sum())} 张，正确 {right} 张")

print(f"测试集 {len(true_ids)} 张，正确 {int((pred_ids == true_ids).sum())} 张")
print(f"测试集准确率：{acc:.2%}")

with open(ACC_PATH, "w", encoding="utf-8") as f:
    ____                                      # 填空11：把准确率写进文件
print(f"准确率已写入 {ACC_PATH}")
