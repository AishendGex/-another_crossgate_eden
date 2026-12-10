# -*- coding: utf-8 -*-
"""
场景四 第 5 步：两个模型比一比，再对照台账

数据：提交资料/三段/test/、提交资料/9月批次/、资源包/线路台账.csv
运行：python 资源包/step5-鲁棒性测试.py
填空：8 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

只看整体准确率会被「正常」这一大类糊弄过去，
所以按类别分别算召回率，看自爆到底抓到多少；
再拿台账里各线路的既有自爆片数定一条重点关注线。
"""
import json
import os
import pickle

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import accuracy_score, confusion_matrix, recall_score

DATA_DIR = "资源包"
OUT_DIR = "提交资料"
BATCH_DIR = os.path.join(OUT_DIR, "9月批次")
TEST_DIR = os.path.join(OUT_DIR, "三段", "test")
REPORT_PATH = os.path.join(BATCH_DIR, "robust_report.json")

MODELS = [("原始", "resnet_raw.h5"), ("增强", "resnet_aug.h5")]

with open(os.path.join(BATCH_DIR, "label_map.pkl"), "rb") as f:
    class_names = pickle.load(f)
print("类别顺序：", class_names)

test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=(224, 224),
    batch_size=4,
    label_mode="categorical",
    class_names=class_names,
    shuffle=False,
)
y_true = np.concatenate([np.argmax(y.numpy(), axis=1) for _, y in test_ds])

result = {}
for tag, fname in MODELS:
    model = tf.keras.models.load_model(os.path.join(BATCH_DIR, fname))
    prob = model.predict(test_ds, verbose=0)
    y_pred = np.argmax(prob, axis=1)
    acc = accuracy_score(y_true, y_pred)  # 填空11：整体准确率
    per_recall = recall_score(y_true, y_pred, average=None, labels=list(range(len(class_names))))  # 填空12：每个类别各一个召回率
    print("%s模型：准确率 %.4f" % (tag, acc))
    for name, value in zip(class_names, per_recall):
        print("  %-8s 召回率 %.4f" % (name, value))
    result[tag] = {
        "accuracy": round(float(acc), 4),
        "recall": {name: round(float(v), 4) for name, v in zip(class_names, per_recall)},
        "confusion": confusion_matrix(y_true, y_pred, labels=list(range(len(class_names)))).tolist(),
    }

baseline = float(np.mean(y_true == class_names.index("normal")))
print("基线（全判正常）准确率：%.4f" % baseline)

# 上面循环跑完，per_recall 留下的是最后一个模型（增强版）的各类召回率
baseline_recall = 1 / len(class_names)  # 填空13：随机猜的召回率基线
target_recall = float(per_recall[class_names.index("minor")])
conclusion = "Improved" if target_recall > baseline_recall else "Needs More Data"  # 填空14：比基线高就算学到了东西
print("基线召回率 %.4f，minor 召回率 %.4f，结论 %s" % (baseline_recall, target_recall, conclusion))

# 填空5：读入线路台账
ledger = pd.read_csv(os.path.join(DATA_DIR, "线路台账.csv"))

print("台账读入", len(ledger), "行")

# 填空6：去掉台账重复提交的行
ledger = ledger.drop_duplicates()

print("台账去重后", len(ledger), "行")

# 填空7：重点关注线的判定阈值
focus_line = ledger["broken_found"].mean() + 1.5 * ledger["broken_found"].std()

focus = ledger[ledger["broken_found"] > focus_line]
print("重点关注线 %.2f，超过的线路 %d 条" % (float(focus_line), len(focus)))

report = {
    "class_names": class_names,
    "baseline_accuracy": round(baseline, 4),
    "baseline_recall": round(float(baseline_recall), 4),
    "conclusion": conclusion,
    "models": result,
    "ledger_rows": int(len(ledger)),
    "focus_line": round(float(focus_line), 2),
    "focus_lines": focus["line_id"].tolist(),
}

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    # 填空8：把报告写成 JSON 文件
    json.dump(report, f, ensure_ascii=False, indent=2)

print("已写入", REPORT_PATH)
