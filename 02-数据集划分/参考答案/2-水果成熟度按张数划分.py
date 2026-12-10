# -*- coding: utf-8 -*-
"""
题目 2：水果成熟度 —— 按固定张数划分（每类 3 张）

【任务】
资源包/fruit_split/ 下有 3 个类别目录：unripe、ripe、overripe，每类 5 张。
这次不按比例，直接指定每类训练集放 3 张，
剩下的全部进测试集。

【填空】共 4 处。
【期望结果】每类训练 3 张、测试 2 张，合计训练 9 张、测试 6 张。
"""
import os
import random
import shutil

data_folder     = "资源包/fruit_split"  # 填空1：水果图所在的目录
train_folder    = "提交资料/题目2/训练集"
test_folder     = "提交资料/题目2/测试集"
classes         = ("unripe", "ripe", "overripe")
TRAIN_PER_CLASS = 3  # 填空2：每类放进训练集的张数

random.seed(42)

for cls in classes:
    cls_dir = os.path.join(data_folder, cls)  # 填空3：这一类别的文件夹名
    files = os.listdir(cls_dir)
    random.shuffle(files)

    out_train = os.path.join(train_folder, cls)
    out_test  = os.path.join(test_folder, cls)
    os.makedirs(out_train, exist_ok=True)
    os.makedirs(out_test, exist_ok=True)

    for i, name in enumerate(files):  # 填空4：这一类别的图片文件名
        if i < TRAIN_PER_CLASS:  # 序号小于设定值的进训练集
            shutil.copy(os.path.join(cls_dir, name), os.path.join(out_train, name))
        else:
            shutil.copy(os.path.join(cls_dir, name), os.path.join(out_test, name))
