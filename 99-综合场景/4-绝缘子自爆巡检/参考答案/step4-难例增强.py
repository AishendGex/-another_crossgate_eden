# -*- coding: utf-8 -*-
"""
场景四 第 4 步：只对最难的一类做增强，再训一版

数据：提交资料/三段/（由第 2 步生成）
运行：python 资源包/step4-难例增强.py
填空：1 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

三类里「轻微破损」最难分：它只比正常少一片边缘，和正常几乎是同一张图。
训练集里这只有 4 张，模型学不出这个细微差别。
所以只对这一类的训练图做旋转、翻转、调亮度，每张变成 4 张，其余两类原样。
测试集不动——测试集动过，评估结果就不能用了。
"""
import json
import os
import shutil

import numpy as np
import tensorflow as tf
from PIL import Image, ImageEnhance
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.models import Sequential

OUT_DIR = "提交资料"
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
AUG_DIR = os.path.join(OUT_DIR, "三段_增强")
BATCH_DIR = os.path.join(OUT_DIR, "9月批次")
MODEL_PATH = os.path.join(BATCH_DIR, "resnet_aug.h5")
PLAN_PATH = os.path.join(BATCH_DIR, "aug_plan.json")

HARD_CLASS = "minor"
IMG_SIZE = 224
BATCH_SIZE = 4
EPOCHS = 12
SEED = 42

# 四个动作：左右翻转、逆时针 12 度、顺时针 12 度、亮度 0.85
AUG_PLAN = [
    {"name": "flip", "mode": "flip"},
    {"name": "rot_left", "mode": "rotate", "angle": 12},
    {"name": "rot_right", "mode": "rotate", "angle": -12},
    {"name": "dark", "mode": "bright", "factor": 0.85},
]

tf.random.set_seed(SEED)
os.makedirs(BATCH_DIR, exist_ok=True)


def apply_aug(im, plan):
    if plan["mode"] == "flip":
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    if plan["mode"] == "rotate":
        return im.rotate(plan["angle"], resample=Image.BICUBIC, expand=False)
    return ImageEnhance.Brightness(im).enhance(plan["factor"])


if os.path.isdir(AUG_DIR):
    shutil.rmtree(AUG_DIR)

made = 0
for part in ("train", "val", "test"):
    for cls in sorted(os.listdir(os.path.join(SPLIT_DIR, part))):
        src_dir = os.path.join(SPLIT_DIR, part, cls)
        dst_dir = os.path.join(AUG_DIR, part, cls)
        os.makedirs(dst_dir, exist_ok=True)
        for name in sorted(os.listdir(src_dir)):
            shutil.copy(os.path.join(src_dir, name), os.path.join(dst_dir, name))

# 只对训练集里的难类做增强，验证集和测试集一张都不动
hard_dir = os.path.join(AUG_DIR, "train", HARD_CLASS)
for name in sorted(os.listdir(os.path.join(SPLIT_DIR, "train", HARD_CLASS))):
    stem = os.path.splitext(name)[0]
    with Image.open(os.path.join(hard_dir, name)) as im:
        im = im.convert("RGB")
        for plan in AUG_PLAN:
            out = apply_aug(im, plan)
            out.save(os.path.join(hard_dir, "%s_%s.jpg" % (stem, plan["name"])), quality=92)
            made += 1

print("难类 %s 训练图增强 %d 张" % (HARD_CLASS, made))
print("增强后训练集各类张数：")
for cls in sorted(os.listdir(os.path.join(AUG_DIR, "train"))):
    print("  %-8s %d" % (cls, len(os.listdir(os.path.join(AUG_DIR, "train", cls)))))

with open(PLAN_PATH, "w", encoding="utf-8") as f:
    # 填空1：把本次的增强方案写成 JSON
    json.dump({"hard_class": HARD_CLASS, "plan": AUG_PLAN}, f, ensure_ascii=False, indent=2)

class_names = sorted(os.listdir(os.path.join(AUG_DIR, "train")))
train_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(AUG_DIR, "train"),
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    class_names=class_names,
    shuffle=True,
    seed=SEED,
)
val_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(AUG_DIR, "val"),
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    class_names=class_names,
    shuffle=False,
)

base = ResNet50(weights="imagenet", include_top=False, input_shape=(IMG_SIZE, IMG_SIZE, 3))
base.trainable = False

model = Sequential([
    base,
    GlobalAveragePooling2D(),
    Dense(128, activation="relu"),
    Dropout(0.4),
    Dense(len(class_names), activation="softmax"),
])
model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])

history = model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, verbose=2)
model.save(MODEL_PATH)

print("训练集最终准确率：%.4f" % history.history["accuracy"][-1])
print("验证集最终准确率：%.4f" % history.history["val_accuracy"][-1])
print("模型已保存至", MODEL_PATH)
print("增强方案已保存至", PLAN_PATH)
