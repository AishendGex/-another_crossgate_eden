# -*- coding: utf-8 -*-
"""
题目 3：建筑垃圾 —— 用 random.sample 划分（6:4）

【任务】
资源包/rubbish/ 里有 20 张图片。
这次不用切片，改用 random.sample 先抽出测试集，
剩下的自然就是训练集。

【填空】共 7 处。
【期望结果】训练集 12 张，测试集 8 张。
"""
import os
import random
import shutil

data_folder  = "资源包/rubbish"  # 填空1：建筑垃圾图所在的目录
train_folder = "提交资料/题目3/训练集"  # 填空2：训练集输出目录
test_folder  = "提交资料/题目3/测试集"  # 填空3：测试集输出目录

test_ratio  = 0.4  # 填空4：测试集占的比例

random.seed(42)
data_files = os.listdir(data_folder)

n_test = int(len(data_files) * test_ratio)
test_files  = random.sample(data_files, n_test)  # 填空5：抽出 n_test 个当测试集
train_files = [f for f in data_files if f not in test_files]  # 剩下的就是训练集

os.makedirs(train_folder, exist_ok=True)  # 填空6：建立训练集目录，已存在也不报错
os.makedirs(test_folder, exist_ok=True)  # 填空7：建立测试集目录，已存在也不报错

for name in train_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(train_folder, name))
for name in test_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(test_folder, name))
