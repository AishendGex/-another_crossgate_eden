# -*- coding: utf-8 -*-
"""
题目 3：建筑垃圾 —— 用 glob 按后缀取文件，坏图写进日志文件

【任务】
资源包/rubbish/ 里有 22 张图片（20 张好图 + 2 张坏图）和 1 个 txt 文件。要求：
    1. 用 glob 按 .jpg / .png / .jpeg 三种后缀取文件，路径全部收集进 paths
    2. 用 cv2.imdecode() 读图，剔除坏图
    3. 好图复制到 提交资料/清洗后/rubbish/
    4. 坏图路径写进 提交资料/清洗后/rubbish_error_log.txt，一行一个

【填空】共 2 处（共 2 行）。
【期望结果】清洗后 20 张，日志文件里 2 行。
"""
import os
import glob
import shutil
import cv2, numpy as np  # numpy 供 fromfile 使用

data_folder = "资源包/rubbish"                        # 数据集路径
out_folder  = "提交资料/清洗后/rubbish"                # 好图输出路径
log_path    = "提交资料/清洗后/rubbish_error_log.txt"  # 坏图日志

os.makedirs(out_folder, exist_ok=True)

# 用 glob 按三种图片后缀取文件，路径全部收集进 paths
paths = []
for ext in (".jpg", ".png", ".jpeg"):
    paths.extend(glob.glob(os.path.join(data_folder, "*" + ext)))  # 填空1：把这一种后缀的图片收进来

error_log = []
for src in paths:
    if cv2.imdecode(np.fromfile(src, dtype=np.uint8), cv2.IMREAD_COLOR) is None:  # cv2.imread 不支持中文路径
        error_log.append(src)
        continue
    shutil.copy(src, os.path.join(out_folder, os.path.basename(src)))

with open(log_path, "w", encoding="utf-8") as f:
    for path in error_log:
        f.write(path + "\n")  # 填空2：把这一条路径写进日志文件，一行一个
