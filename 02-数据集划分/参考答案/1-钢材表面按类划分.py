# -*- coding: utf-8 -*-
"""
题目 1：钢材表面 —— 按类别分别划分（7:3）

【任务】
资源包/steel_split/ 下有 3 个类别目录：normal、scratch、rust，每类 5 张。
按类别分别划分，每一类都按 7:3 分，结果存到：
    提交资料/题目1/训练集/<类别名>/
    提交资料/题目1/测试集/<类别名>/

【填空】共 4 处。
【期望结果】每类训练 3 张、测试 2 张，合计训练 9 张、测试 6 张。
"""
import os
import random
import shutil

# 数据集目录，以实际路径为准，可以直接复制
#   资源包/steel_split/
#       normal/    5 张
#       scratch/   5 张
#       rust/      5 张
DATA_ROOT    = "资源包/steel_split"  # 填空1：数据集根目录
train_folder = "提交资料/题目1/训练集"
test_folder  = "提交资料/题目1/测试集"

classes = ("normal", "scratch", "rust")  # 填空2：三个类别名

train_ratio = 0.7  # 填空3：训练集占的比例

random.seed(42)

for cls in classes:
    cls_dir = os.path.join(DATA_ROOT, cls)  # 填空4：这一类别的文件夹名
    files = os.listdir(cls_dir)
    random.shuffle(files)

    split = int(len(files) * train_ratio)
    out_train = os.path.join(train_folder, cls)
    out_test  = os.path.join(test_folder, cls)
    os.makedirs(out_train, exist_ok=True)
    os.makedirs(out_test, exist_ok=True)

    for name in files[:split]:
        shutil.copy(os.path.join(cls_dir, name), os.path.join(out_train, name))
    for name in files[split:]:
        shutil.copy(os.path.join(cls_dir, name), os.path.join(out_test, name))
