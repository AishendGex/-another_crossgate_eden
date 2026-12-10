# -*- coding: utf-8 -*-
"""
题目 6：综合案例

【任务】
数据不再从 资源包 里读，而是读 01-数据清洗与准备 模块的产出：
    ../01-数据清洗与准备/提交资料/清洗后/steel_split/
里面是 3 个类别目录 normal、scratch、rust，各 5 张，已经清洗过没有坏图。

要求：
    1. 按类别划分，每类 7:3
    2. 结果存到 提交资料/题目6/训练集/<类别>/ 和 提交资料/题目6/测试集/<类别>/
    3. 运行本题前，先把 01 模块的题 2 跑通

【填空】共 4 处。
【期望结果】每类训练 3 张、测试 2 张，合计训练 9 张、测试 6 张。
"""
import os
import random
import shutil

input_dataset_dir  = "../01-数据清洗与准备/提交资料/清洗后/steel_split"  # 填空1：上一步清洗后的数据目录
output_dataset_dir = "提交资料/题目6"  # 填空2：本题结果的输出目录

TRAIN_RATIO = 0.7  # 填空3：训练集占的比例

random.seed(42)

classes = sorted([d for d in os.listdir(input_dataset_dir) if os.path.isdir(os.path.join(input_dataset_dir, d))])  # 填空4：从数据目录里列出三个类别文件夹

for cls in classes:
    cls_dir = os.path.join(input_dataset_dir, cls)
    files = os.listdir(cls_dir)
    random.shuffle(files)

    split = int(len(files) * TRAIN_RATIO)
    out_train = os.path.join(output_dataset_dir, "训练集", cls)
    out_test  = os.path.join(output_dataset_dir, "测试集", cls)
    os.makedirs(out_train, exist_ok=True)
    os.makedirs(out_test, exist_ok=True)

    for name in files[:split]:
        shutil.copy(os.path.join(cls_dir, name), os.path.join(out_train, name))
    for name in files[split:]:
        shutil.copy(os.path.join(cls_dir, name), os.path.join(out_test, name))
