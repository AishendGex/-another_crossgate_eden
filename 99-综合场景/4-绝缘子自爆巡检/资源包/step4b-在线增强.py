# -*- coding: utf-8 -*-
"""
场景四 第 4 步（补充）：训练时在线增强

数据：提交资料/三段/（由第 2 步生成）
运行：python 资源包/step4b-在线增强.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

上一步是把增强图先落盘、再重新读回来，一张变四张，占硬盘也慢。
这一步换一条路：图不落盘，把增强层直接摆在模型最前面，
每一轮训练现场随机变一次，同一张图每轮看到的都不一样。

增强层只在训练时生效，predict 和 evaluate 时自动跳过，
所以验证集和测试集不用另外处理。
"""
import os

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.layers import (Dense, Dropout, GlobalAveragePooling2D,
                                     RandomBrightness, RandomContrast, RandomFlip,
                                     RandomRotation)
from tensorflow.keras.models import Sequential

OUT_DIR = "提交资料"
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
BATCH_DIR = os.path.join(OUT_DIR, "9月批次")
MODEL_PATH = os.path.join(BATCH_DIR, "resnet_online.keras")  # 增强层存不进 .h5，要用 .keras 格式

IMG_SIZE = 224
BATCH_SIZE = 4
EPOCHS = 12
SEED = 42

tf.random.set_seed(SEED)
os.makedirs(BATCH_DIR, exist_ok=True)

class_names = sorted(os.listdir(os.path.join(SPLIT_DIR, "train")))
print("类别顺序：", class_names)

train_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(SPLIT_DIR, "train"),
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    class_names=class_names,
    shuffle=True,
    seed=SEED,
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(SPLIT_DIR, "val"),
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    class_names=class_names,
    shuffle=False,
)

base = ResNet50(weights="imagenet", include_top=False, input_shape=(IMG_SIZE, IMG_SIZE, 3))
base.trainable = False

# 旋转层的参数是比例不是度数：转 25 度，要写成 25 / 360
model = Sequential([
    ____,                                     # 填空8：训练时随机左右翻转，输入尺寸一并给出
    RandomRotation(____),                     # 填空9：随机旋转 25 度
    RandomBrightness(____),                   # 填空10：亮度抖动幅度 0.3
    RandomContrast(0.3),
    base,
    GlobalAveragePooling2D(),
    Dense(128, activation="relu"),
    Dropout(0.4),
    Dense(len(class_names), activation="softmax"),
])

model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
print("可训练参数：", sum(int(np.prod(w.shape)) for w in model.trainable_weights))

history = model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, verbose=2)
model.save(MODEL_PATH)

print("训练集最终准确率：%.4f" % history.history["accuracy"][-1])
print("验证集最终准确率：%.4f" % history.history["val_accuracy"][-1])
print("模型已保存至", MODEL_PATH)
