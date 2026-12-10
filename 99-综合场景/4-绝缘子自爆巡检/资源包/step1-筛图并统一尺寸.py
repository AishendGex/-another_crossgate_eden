# -*- coding: utf-8 -*-
"""
场景四 第 1 步：筛图并统一尺寸

数据：资源包/绝缘子/{broken,minor,normal}/，每类 6 张 1024×1024
运行：python 资源包/step1-筛图并统一尺寸.py
填空：2 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

遍历三个类别目录，跳过非图片文件，坏图记进日志，
其余统一缩到 224×224——ResNet50 的输入就是 224，先缩好省得训练时再改。
"""
import json
import os
import re

from PIL import Image

DATA_DIR = ____                                 # 填空1：三个类别目录的上级目录
OUT_DIR = "提交资料"
IMG_SIZE = 224
OUT_IMG = os.path.join(OUT_DIR, "绝缘子_224")
LIST_PATH = os.path.join(OUT_DIR, "有效图清单.json")
BAD_PATH = os.path.join(OUT_DIR, "坏图清单.txt")

os.makedirs(OUT_IMG, exist_ok=True)

class_names = sorted(os.listdir(DATA_DIR))
print("类别顺序：", class_names)

valid = {}
errors = []

for cls in class_names:
    src_dir = os.path.join(DATA_DIR, cls)
    keep = []
    for name in sorted(os.listdir(src_dir)):
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        src = os.path.join(src_dir, name)
        dst_name = cls + "_" + name
        try:
            with Image.open(src) as im:
                im = im.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
                im.save(os.path.join(OUT_IMG, dst_name), quality=92)
        except Exception as exc:
            errors.append("%s\t%s" % (name, exc))
            continue
        # 填空2：从文件名里取出 8 位拍摄日期
        m = ____
        keep.append({"file": dst_name, "shot_date": m.group(0) if m else ""})
    valid[cls] = keep
    print("%-8s 有效 %d 张" % (cls, len(keep)))

with open(LIST_PATH, "w", encoding="utf-8") as f:
    json.dump({"class_names": class_names, "files": valid}, f, ensure_ascii=False, indent=2)

with open(BAD_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(errors))

print("统一尺寸：%d×%d，已写入 %s" % (IMG_SIZE, IMG_SIZE, OUT_IMG))
print("有效图片", sum(len(v) for v in valid.values()), "张，坏图", len(errors), "张")
