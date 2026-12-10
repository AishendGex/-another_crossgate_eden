# -*- coding: utf-8 -*-
"""
题目 4：安全帽佩戴 —— 统一图片尺寸

【任务】
资源包/helmet/ 里有 11 张图片（10 张好图 + 1 张坏图）和 1 个 notes.txt。要求：
    1. 用 glob 取出目录下所有 .jpg 文件
    2. 读不出来的图直接跳过
    3. 统一缩放到 IMG_SIZE × IMG_SIZE，存到 提交资料/统一尺寸/helmet/

【填空】共 1 处。
【期望结果】输出 10 张，每张 128×128（img.shape 打印为 (128, 128, 3)）。
"""
import os
import glob
import cv2, numpy as np  # numpy 供 fromfile 使用

data_folder = "资源包/helmet"
out_folder  = "提交资料/统一尺寸/helmet"

IMG_SIZE = 128  # 目标尺寸

os.makedirs(out_folder, exist_ok=True)

paths = glob.glob(os.path.join(data_folder, "*.jpg"))

for src in paths:
    img = cv2.imdecode(np.fromfile(src, dtype=np.uint8), cv2.IMREAD_COLOR)  # cv2.imread 不支持中文路径
    if img is None:
        continue
    # 填空1：缩放后的目标宽高
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    cv2.imencode('.jpg', img)[1].tofile(os.path.join(out_folder, os.path.basename(src)))  # cv2.imwrite 同样不支持中文路径

print("完成，共输出", len(os.listdir(out_folder)), "张")
