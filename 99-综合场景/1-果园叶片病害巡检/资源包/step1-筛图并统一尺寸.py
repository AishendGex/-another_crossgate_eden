# -*- coding: utf-8 -*-
"""
场景一 第 1 步：筛图并统一尺寸

数据：资源包/叶片/，healthy、early、severe 三个类别目录各 6 张 1024×1024
运行：python 资源包/step1-筛图并统一尺寸.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

目录名里带中文，读写图片用 Pillow，不用 cv2.imread / cv2.imwrite。
"""
import json
import os
import re
import shutil

from PIL import Image

DATA_DIR = ____                                   # 填空1：三个类别目录所在的上级目录
OUT_DIR = "提交资料"
CLEAN_DIR = os.path.join(OUT_DIR, "叶片_128")
LIST_PATH = os.path.join(OUT_DIR, "有效图清单.json")
BAD_LOG = os.path.join(OUT_DIR, "坏图清单.txt")
IMG_SIZE = 128

os.makedirs(OUT_DIR, exist_ok=True)

class_names = sorted([d for d in os.listdir(DATA_DIR)
                      if os.path.isdir(os.path.join(DATA_DIR, d))])
print("类别顺序：", class_names)

if os.path.exists(CLEAN_DIR):
    shutil.rmtree(CLEAN_DIR)

bad_files = []
valid_files = []

for label_id, cls in enumerate(class_names):
    src_dir = os.path.join(DATA_DIR, cls)
    dst_dir = os.path.join(CLEAN_DIR, cls)
    os.makedirs(dst_dir, exist_ok=True)

    for name in sorted(os.listdir(src_dir)):
        if ____:                                   # 填空2：不是图片格式就跳过
            continue

        src = os.path.join(src_dir, name)
        try:
            img = Image.open(src).convert("RGB")
        except Exception:
            bad_files.append(cls + "/" + name)
            continue

        img = img.resize((IMG_SIZE, IMG_SIZE))
        img.save(os.path.join(dst_dir, name), quality=92)

        m = ____                                  # 填空3：从文件名里取出 8 位拍摄日期
        valid_files.append({
            "file": name,
            "label": cls,
            "label_id": label_id,
            "shoot_date": m.group(0) if m else "",
        })

with open(LIST_PATH, "w", encoding="utf-8") as f:
    json.dump({"class_names": class_names, "files": valid_files}, f,
              ensure_ascii=False, indent=2)

with open(BAD_LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(bad_files))

print("有效图片 %d 张，坏图 %d 张" % (len(valid_files), len(bad_files)))
for cls in class_names:
    dates = sorted({r["shoot_date"] for r in valid_files if r["label"] == cls})
    n = sum(1 for r in valid_files if r["label"] == cls)
    print("  %-8s %d 张，拍摄日期 %s" % (cls, n, " ~ ".join(dates) if dates else "未取到"))
print("统一尺寸：%d×%d，已写入 %s" % (IMG_SIZE, IMG_SIZE, CLEAN_DIR))
