# -*- coding: utf-8 -*-
"""
题目 2：钢材表面 —— 子文件夹名就是类别

【任务】
资源包/steel_split/ 下面有 3 个文件夹：normal、scratch、rust，一个文件夹就是一个类别，
根目录下还放着一个说明.txt。每个类别里都是图片混着 txt 文件和坏图。要求：
    1. 先取出根目录下的所有子文件夹名，作为类别列表 classes
    2. 逐个类别清洗：跳过非图片文件，剔除坏图
    3. 结果存到 提交资料/清洗后/steel_split/<类别>/

【填空】共 1 处（共 1 行）。
【期望结果】3 个类别各 5 张，error_log 里 3 条。
"""
import os
import shutil
import cv2, numpy as np  # numpy 供 fromfile 使用

data_folder = "资源包/steel_split"           # 数据集根目录
out_root    = "提交资料/清洗后/steel_split"  # 清洗后总输出目录

os.makedirs(out_root, exist_ok=True)

# 填空1：三个类别文件夹的名字
classes = [d for d in os.listdir(data_folder) if os.path.isdir(os.path.join(data_folder, d))]

error_log = []
for cls in classes:
    cls_dir = os.path.join(data_folder, cls)
    out_dir = os.path.join(out_root, cls)
    os.makedirs(out_dir, exist_ok=True)

    for name in os.listdir(cls_dir):
        # 不是图片的文件直接跳过
        if not name.lower().endswith((".jpg", ".png", ".jpeg")):
            continue
        src = os.path.join(cls_dir, name)
        # 读不出来的坏图记进日志
        if cv2.imdecode(np.fromfile(src, dtype=np.uint8), cv2.IMREAD_COLOR) is None:  # cv2.imread 不支持中文路径
            error_log.append(src)
            continue
        shutil.copy(src, os.path.join(out_dir, name))
