# -*- coding: utf-8 -*-
"""
任务4-模块1：ResNet50 二分类模型搭建与生成
运行环境：Python 3.10.13 + TensorFlow 2.15.1（见环境安装指南）
运行方式：将本文件与 data 文件夹放在同一目录，执行
    python resnet50_binary_train.py
流程：data 按 8:2 划分 -> 读取预处理 -> 迁移学习搭建模型 -> 训练 -> 保存 .h5 -> 重新加载验证
"""

from pathlib import Path
import os
import random
import shutil

import tensorflow as tf

# ==================== 超参数 ====================
IMAGE_PATH = "猫狗模型训练/data"
TRAIN_PATH = "猫狗模型训练/train"
TEST_PATH = "猫狗模型训练/test"
TRAINING_RATIO = 0.8
IMG_SIZE = (224, 224)
# 注意：本课程数据量较小（每类10张，训练集每类8张），
# 批次过大导致每个 epoch 只有 1 步更新，因此使用 8。
# 数据量充足时可恢复为 32。
BATCH_SIZE = 8
EPOCHS = 10
LEARNING_RATE = 0.001
SEED = 42
MODEL_PATH = Path("resnet50_binary.h5")
# ===============================================

# 固定随机种子，使每次划分尽量一致。
tf.keras.utils.set_random_seed(SEED)
try:
    tf.config.experimental.enable_op_determinism()
except Exception:
    pass

# 参考任务3：os.listdir -> random.shuffle -> 按分割点切片。
class_names = os.listdir(IMAGE_PATH)
class_names = sorted([x for x in class_names if not x.startswith(".")])
print("类别顺序：", class_names)

# train/test 是从 data 生成的副本。重新运行时先清空旧副本。
for output_dir in (TRAIN_PATH, TEST_PATH):
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
os.makedirs(TRAIN_PATH, exist_ok=True)
os.makedirs(TEST_PATH, exist_ok=True)

random.seed(SEED)
total_train = 0
total_test = 0

# 按类别分别打乱，再把约80%复制到 train、约20%复制到 test。
for class_name in class_names:
    class_path = os.path.join(IMAGE_PATH, class_name)
    image_files = os.listdir(class_path)
    image_files = [
        x for x in image_files if x[-18:] != ".ipynb_checkpoints"
    ]
    random.shuffle(image_files)

    num_train = int(len(image_files) * TRAINING_RATIO)
    train_files = image_files[:num_train]
    test_files = image_files[num_train:]

    train_class_path = os.path.join(TRAIN_PATH, class_name)
    test_class_path = os.path.join(TEST_PATH, class_name)
    os.makedirs(train_class_path, exist_ok=True)
    os.makedirs(test_class_path, exist_ok=True)

    for file_name in train_files:
        shutil.copy2(
            os.path.join(class_path, file_name),
            os.path.join(train_class_path, file_name),
        )
    for file_name in test_files:
        shutil.copy2(
            os.path.join(class_path, file_name),
            os.path.join(test_class_path, file_name),
        )

    total_train += len(train_files)
    total_test += len(test_files)
    print(
        f"{class_name}：源数据 {len(image_files)} 张，"
        f"训练集 {len(train_files)} 张，测试集 {len(test_files)} 张"
    )

total = total_train + total_test
print(f"划分完成：训练集 {total_train}/{total}，测试集 {total_test}/{total}")

# 从已经生成的 train 和 test 读取图片。
train_raw = tf.keras.utils.image_dataset_from_directory(
    TRAIN_PATH,
    class_names=class_names,
    shuffle=True,
    seed=SEED,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
)
test_raw = tf.keras.utils.image_dataset_from_directory(
    TEST_PATH,
    class_names=class_names,
    shuffle=False,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
)
print(f"标签0：{class_names[0]}；标签1：{class_names[1]}")

preprocess = tf.keras.applications.resnet50.preprocess_input
train_ds = train_raw.map(
    lambda images, labels: (preprocess(images), labels),
    num_parallel_calls=tf.data.AUTOTUNE,
).prefetch(tf.data.AUTOTUNE)
test_ds = test_raw.map(
    lambda images, labels: (preprocess(images), labels),
    num_parallel_calls=tf.data.AUTOTUNE,
).prefetch(tf.data.AUTOTUNE)

# 加载预训练 ResNet50，并添加二分类输出层。
base_model = tf.keras.applications.ResNet50(
    weights="imagenet",
    include_top=False,
    input_shape=(*IMG_SIZE, 3),
    pooling="avg",
)
base_model.trainable = False

inputs = tf.keras.Input(shape=(*IMG_SIZE, 3), name="image")
features = base_model(inputs, training=False)
features = tf.keras.layers.Dropout(0.2, name="dropout")(features)
outputs = tf.keras.layers.Dense(
    1, activation="sigmoid", name="binary_output"
)(features)
model = tf.keras.Model(inputs=inputs, outputs=outputs, name="resnet50_binary")

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="binary_crossentropy",
    metrics=["accuracy"],
)
model.summary()

# 第一模块只训练并保存；测试集评估留到下一模块。
model.fit(train_ds, epochs=EPOCHS)

model.save(MODEL_PATH)
print(f"模型已保存：{MODEL_PATH.resolve()}")
print(f"文件大小：{MODEL_PATH.stat().st_size / 1024 / 1024:.2f} MB")

# 只验证文件能否重新加载，不在本模块使用测试集计算指标。
reloaded_model = tf.keras.models.load_model(MODEL_PATH)
print("重新加载成功，模型名称：", reloaded_model.name)
print("下一模块可使用 test_ds 完成正确率、混淆矩阵等评估。")
