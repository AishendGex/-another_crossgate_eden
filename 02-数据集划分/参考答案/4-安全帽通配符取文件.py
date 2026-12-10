# -*- coding: utf-8 -*-
"""
题目 4：安全帽佩戴 —— 用 glob 取文件列表（8:2）

【任务】
资源包/helmet/ 里有 10 张图片：戴安全帽 5 张、没戴 5 张，平铺在同一层。
这次不用 os.listdir，改用 glob 按通配符取出所有图片文件，
再用 basename 从完整路径里取出文件名。

【填空】共 5 处。
【期望结果】训练集 8 张，测试集 2 张。
"""
import glob
import os
import random
import shutil

data_folder  = "资源包/helmet"  # 填空1：安全帽图所在的目录
train_folder = "提交资料/题目4/训练集"  # 填空2：训练集输出目录
test_folder  = "提交资料/题目4/测试集"  # 填空3：测试集输出目录

train_ratio = 0.8  # 填空4：训练集占的比例

random.seed(42)
paths = glob.glob(os.path.join(data_folder, "*.jpg"))  # 填空5：只匹配 jpg 图片的写法
files = [os.path.basename(p) for p in paths]  # 从完整路径里取出文件名
random.shuffle(files)

split = int(len(files) * train_ratio)
train_files = files[:split]
test_files  = files[split:]

os.makedirs(train_folder, exist_ok=True)
os.makedirs(test_folder, exist_ok=True)

for name in train_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(train_folder, name))
for name in test_files:
    shutil.copy(os.path.join(data_folder, name), os.path.join(test_folder, name))
