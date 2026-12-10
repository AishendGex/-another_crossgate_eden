# -*- coding: utf-8 -*-
"""
场景一 第 2 步：按类三段划分

数据：提交资料/叶片_128/ 与 提交资料/有效图清单.json（由第 1 步生成）
运行：python 资源包/step2-按类三段划分.py
填空：1 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

每类 6 张按 4:1:1 分成训练、验证、测试，三个类别各分各的，不混在一起抽。
"""
import json
import os
import shutil

from sklearn.model_selection import train_test_split

OUT_DIR = "提交资料"
CLEAN_DIR = os.path.join(OUT_DIR, "叶片_128")
LIST_PATH = os.path.join(OUT_DIR, "有效图清单.json")
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
SEED = 42

with open(LIST_PATH, encoding="utf-8") as f:
    meta = json.load(f)
class_names = meta["class_names"]
files = meta["files"]

for part in ("train", "val", "test"):
    part_dir = os.path.join(SPLIT_DIR, part)
    if os.path.exists(part_dir):
        shutil.rmtree(part_dir)
    os.makedirs(part_dir, exist_ok=True)

total = {"train": 0, "val": 0, "test": 0}

for cls in class_names:
    names = sorted([r["file"] for r in files if r["label"] == cls])

    train, rest = train_test_split(names, test_size=2, random_state=SEED)  # 填空4：先切出这一类的训练集，剩下的留到后面再分
    val, test = train_test_split(rest, test_size=1, random_state=SEED)

    for part, group in (("train", train), ("val", val), ("test", test)):
        part_dir = os.path.join(SPLIT_DIR, part, cls)
        os.makedirs(part_dir, exist_ok=True)
        for name in group:
            shutil.copy(os.path.join(CLEAN_DIR, cls, name), os.path.join(part_dir, name))
        total[part] += len(group)

    print("类别 %-8s 训练 %d / 验证 %d / 测试 %d" % (cls, len(train), len(val), len(test)))

print("合计：训练 %d / 验证 %d / 测试 %d" % (total["train"], total["val"], total["test"]))
print("已写入", SPLIT_DIR)
