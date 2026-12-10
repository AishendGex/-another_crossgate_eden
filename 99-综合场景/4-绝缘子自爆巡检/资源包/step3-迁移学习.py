# -*- coding: utf-8 -*-
"""
场景四 第 3 步：迁移学习（ResNet50 换顶层）

数据：提交资料/三段/（由第 2 步生成）
运行：python 资源包/step3-迁移学习.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

真实线路里一次自爆都难碰上，能收集到的样本只有十几张，
从零训一个卷积网络不可能收敛，所以借 ImageNet 上训好的 ResNet50：
把它的卷积主干整套搬过来冻住，只换最上面那一层分类头重新训。

主干里的第一个卷积用了 7×7、步长 2、padding=same，
224 的图进去先降到 112，不会在开头就把绝缘子串的细节磨掉。
这些都在 ResNet50 内部写好了，本题不要求自己搭。
"""
import json
import os
import pickle

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.models import Sequential

OUT_DIR = "提交资料"
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
LIST_PATH = os.path.join(OUT_DIR, "有效图清单.json")

BATCH_MONTH = ____                              # 填空4：本批影像的拍摄月份
IMG_SIZE = 224
BATCH_SIZE = 4
EPOCHS = 12
SEED = 42

BATCH_DIR = os.path.join(OUT_DIR, "%d月批次" % BATCH_MONTH)
MODEL_PATH = os.path.join(BATCH_DIR, "resnet_raw.h5")
LABEL_PATH = os.path.join(BATCH_DIR, "label_map.pkl")
os.makedirs(BATCH_DIR, exist_ok=True)

tf.random.set_seed(SEED)

with open(LIST_PATH, encoding="utf-8") as f:
    class_names = json.load(f)["class_names"]
print("类别顺序：", class_names)

with open(LABEL_PATH, "wb") as f:
    ____                                        # 填空5：类别顺序存成 pkl，第 5 步要读回来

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

base = ResNet50(weights=____, include_top=False, input_shape=(IMG_SIZE, IMG_SIZE, 3))  # 填空6：预训练权重从哪来
base.trainable = False

model = Sequential([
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
