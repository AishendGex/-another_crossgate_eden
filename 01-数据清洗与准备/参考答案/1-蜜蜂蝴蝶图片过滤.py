# -*- coding: utf-8 -*-
"""
题目 1：蜜蜂与蝴蝶 —— 把不是图片的文件挡在门外

【任务】
资源包/bee_butterfly/ 里一共 14 个文件：10 张正常图片、2 张损坏图片、
2 个 txt 文本文件。要求：
    1. 遍历目录，跳过所有不是图片的文件
    2. 用 cv2.imdecode() 读图，判断是否损坏，损坏的路径记进 error_log
    3. 正常图片复制到 提交资料/清洗后/bee_butterfly/

【填空】共 2 处。
【期望结果】清洗后 10 张，error_log 里 2 条。
"""
import os
import shutil
import cv2, numpy as np  # numpy 供 fromfile 使用

data_folder = "资源包/bee_butterfly"           # 数据集路径
out_folder  = "提交资料/清洗后/bee_butterfly"  # 清洗后输出路径

os.makedirs(out_folder, exist_ok=True)

error_log = []
for name in os.listdir(data_folder):

    # 填空1：把 txt 这类不是图片的文件挡掉
    if not name.lower().endswith((".jpg", ".png", ".jpeg")):
        continue

    src = os.path.join(data_folder, name)
    image = cv2.imdecode(np.fromfile(src, dtype=np.uint8), cv2.IMREAD_COLOR)  # cv2.imread 不支持中文路径；读不出来会返回 None

    # 填空2：把读不出来的坏图剔掉
    if image is None:
        error_log.append(src)
        continue

    shutil.copy(src, os.path.join(out_folder, name))
