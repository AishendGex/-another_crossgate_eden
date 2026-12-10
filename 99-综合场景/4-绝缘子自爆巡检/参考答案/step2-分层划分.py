# -*- coding: utf-8 -*-
"""
场景四 第 2 步：按类别分层划分

数据：提交资料/绝缘子_224/、提交资料/有效图清单.json（由第 1 步生成）
运行：python 资源包/step2-分层划分.py
填空：1 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

每类只有 6 张，随机抽很容易把某一类整类抽进训练集，测试集一条都没有。
所以按类别各抽各的：每类训练 4、验证 1、测试 1。
"""
import json
import os
import shutil

from sklearn.model_selection import train_test_split

OUT_DIR = "提交资料"
IMG_DIR = os.path.join(OUT_DIR, "绝缘子_224")
LIST_PATH = os.path.join(OUT_DIR, "有效图清单.json")
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
SEED = 42

with open(LIST_PATH, encoding="utf-8") as f:
    meta = json.load(f)

class_names = meta["class_names"]
files = meta["files"]

for part in ("train", "val", "test"):
    for cls in class_names:
        os.makedirs(os.path.join(SPLIT_DIR, part, cls), exist_ok=True)

counts = {"train": 0, "val": 0, "test": 0}

for cls in class_names:
    names = [item["file"] for item in files[cls]]
    # 填空1：先切出这一类的训练集，剩下的留到后面再分
    train, rest = train_test_split(names, test_size=2, random_state=SEED)
    val, test = train_test_split(rest, test_size=1, random_state=SEED)

    for part, group in (("train", train), ("val", val), ("test", test)):
        for name in group:
            shutil.copy(os.path.join(IMG_DIR, name), os.path.join(SPLIT_DIR, part, cls, name))
        counts[part] += len(group)

    print("类别 %-8s 训练 %d / 验证 %d / 测试 %d" % (cls, len(train), len(val), len(test)))

print("合计：训练 %d / 验证 %d / 测试 %d" % (counts["train"], counts["val"], counts["test"]))
print("已写入", SPLIT_DIR)
