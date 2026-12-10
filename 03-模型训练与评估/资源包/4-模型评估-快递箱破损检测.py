# -*- coding: utf-8 -*-
"""
题目 4：快递箱破损检测（模型评估）

数据：资源包/快递箱/，train 8 张、test 2 张，damaged、intact 两类
运行：python 资源包/4-模型评估-快递箱破损检测.py
填空：6 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import os

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
# 若报错 module 'keras.preprocessing.image' has no attribute 'ImageDataGenerator'，
# 把下一行换成：from keras.src.legacy.preprocessing.image import ImageDataGenerator
from tensorflow.keras.preprocessing.image import ImageDataGenerator

DATA_DIR = "资源包/快递箱"
TRAIN_DIR = os.path.join(DATA_DIR, "train")
TEST_DIR = os.path.join(DATA_DIR, "test")
OUT_DIR = "提交资料/题目4"
MODEL_PATH = os.path.join(OUT_DIR, "cnn_parcel.h5")
ACC_PATH = os.path.join(OUT_DIR, "accuracy.txt")
IMG_SIZE = 64
BATCH_SIZE = 8
EPOCHS = 3

# ============ 第一部分：训练模型（已给出，不需要修改）============
train_datagen = ImageDataGenerator(rescale=1.0 / 255)

train_generator = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode="binary",
)
print("类别编号：", train_generator.class_indices)

model = Sequential()
model.add(Conv2D(32, (3, 3), activation="relu", input_shape=(IMG_SIZE, IMG_SIZE, 3)))
model.add(MaxPooling2D(pool_size=(2, 2)))
model.add(Conv2D(64, (3, 3), activation="relu"))
model.add(MaxPooling2D(pool_size=(2, 2)))
model.add(Flatten())
model.add(Dense(1, activation="sigmoid"))

model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
model.fit(train_generator, epochs=EPOCHS)

os.makedirs(OUT_DIR, exist_ok=True)
model.save(MODEL_PATH)
print(f"模型已保存至 {MODEL_PATH}")

# ============ 第二部分：评估模型（本题要完成的部分）============
# 1 验证集不再增强，只做和训练集一致的缩放
test_datagen = ImageDataGenerator(____)          # 填空1：像素值缩放到 0~1

# 2 从 test 目录读图，按子文件夹名自动分好类别
test_generator = test_datagen.flow_from_directory(
    TEST_DIR,
    target_size=____,                            # 填空2：统一缩放到 64x64
    batch_size=BATCH_SIZE,
    class_mode=____,                             # 填空3：两类，标签 0 / 1
    shuffle=False,
)

# 3 读回刚保存的模型，确认交付出去的那份文件是对的
model = tf.keras.models.load_model(____)         # 填空4：模型文件路径

# 4 在测试集上评估，返回的第一个是 loss，第二个是 accuracy
loss, accuracy = model.____(test_generator)      # 填空5：评估用哪个方法
print(f"Test Accuracy: {accuracy * 100:.2f}%")

with open(ACC_PATH, "w", encoding="utf-8") as f:
    ____                                         # 填空6：把同一个准确率写进文件
print(f"准确率已写入 {ACC_PATH}")
