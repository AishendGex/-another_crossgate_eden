# -*- coding: utf-8 -*-
"""
题目 5：快递箱完好 —— 三段划分 train/val/test（6:2:2）

【任务】
资源包/parcel/ 里有 10 张图片：完好 5 张、破损 5 张。
要分成三段：训练集、验证集、测试集，比例 6:2:2。
先切出测试集，再从剩下的里切验证集，最后一段是训练集。

【填空】共 4 处。
【期望结果】训练集 6 张，验证集 2 张，测试集 2 张。
"""
import os
import random
import shutil

data_folder  = "资源包/parcel"  # 填空1：快递箱图所在的目录
OUTPUT_DIR   = "提交资料/题目5"

train_folder = os.path.join(OUTPUT_DIR, "训练集")
val_folder   = os.path.join(OUTPUT_DIR, "验证集")
test_folder  = os.path.join(OUTPUT_DIR, "测试集")

val_ratio   = 0.2  # 验证集比例
test_ratio  = 0.2  # 测试集比例

random.seed(42)
data_files = os.listdir(data_folder)
random.shuffle(data_files)  # 填空2：打乱文件顺序

n_total = len(data_files)
n_test = int(n_total * test_ratio)
n_val  = int(n_total * val_ratio)

test_files  = data_files[:n_test]
val_files   = data_files[n_test:n_test + n_val]  # 填空3：验证集要几张
train_files = data_files[n_test + n_val:]  # 填空4：训练集从第几张开始

for folder in (train_folder, val_folder, test_folder):
    os.makedirs(folder, exist_ok=True)

for name in train_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(train_folder, name))
for name in val_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(val_folder, name))
for name in test_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(test_folder, name))
