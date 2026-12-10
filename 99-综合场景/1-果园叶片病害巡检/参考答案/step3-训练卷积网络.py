# -*- coding: utf-8 -*-
"""
场景一 第 3 步：训练卷积网络

数据：提交资料/三段/（由第 2 步生成）
运行：python 资源包/step3-训练卷积网络.py
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

三层卷积 + 三次最大池化，输入 128×128，输出三类。
本批影像拍摄于 2026 年 8 月，模型按批次单独存档，方便下个月重新训练时对照。
"""
import json
import os
import pickle

import tensorflow as tf
from tensorflow.keras.layers import Conv2D, Dense, Dropout, Flatten, MaxPooling2D
from tensorflow.keras.models import Sequential

OUT_DIR = "提交资料"
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
LIST_PATH = os.path.join(OUT_DIR, "有效图清单.json")

BATCH_MONTH = 8  # 填空5：本批影像的拍摄月份
IMG_SIZE = 128
BATCH_SIZE = 8
EPOCHS = 20
SEED = 42

BATCH_DIR = os.path.join(OUT_DIR, "%d月批次" % BATCH_MONTH)
MODEL_PATH = os.path.join(BATCH_DIR, "leaf_cnn.h5")
LABEL_PATH = os.path.join(BATCH_DIR, "label_map.pkl")
os.makedirs(BATCH_DIR, exist_ok=True)

tf.random.set_seed(SEED)

with open(LIST_PATH, encoding="utf-8") as f:
    class_names = json.load(f)["class_names"]
print("类别顺序：", class_names)

with open(LABEL_PATH, "wb") as f:
    pickle.dump(class_names, f)  # 填空6：类别顺序存成 pkl，第 4 步要读回来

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

model = Sequential([
    Conv2D(32, (3, 3), activation="relu", input_shape=(IMG_SIZE, IMG_SIZE, 3)),  # 填空7：第一层卷积层
    MaxPooling2D(pool_size=(2, 2)),
    Conv2D(64, (3, 3), activation="relu"),
    MaxPooling2D(pool_size=(2, 2)),
    Conv2D(128, (3, 3), activation="relu"),
    MaxPooling2D(pool_size=(2, 2)),
    Flatten(),
    Dense(128, activation="relu"),
    Dropout(0.3),
    Dense(len(class_names), activation="softmax"),
])

model.summary()
model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])  # 填空8：三分类 one-hot 标签对应的损失函数

history = model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, verbose=2)
model.save(MODEL_PATH)

print("训练集最终准确率：%.4f" % history.history["accuracy"][-1])
print("验证集最终准确率：%.4f" % history.history["val_accuracy"][-1])
print("模型已保存至", MODEL_PATH)
