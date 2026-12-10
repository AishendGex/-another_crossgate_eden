# -*- coding: utf-8 -*-
"""
场景一 第 4 步：评估与病叶率

数据：提交资料/三段/test/、提交资料/叶片_128/、提交资料/*月批次/（由前三步生成）
      资源包/巡检记录.csv
运行：python 资源包/step4-评估与病叶率.py
填空：3 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

先用测试集算准确率，再让模型把三个地块的 18 张图全判一遍，按地块汇总病叶率。
病叶率超过 15% 就建议整园打药。
"""
import glob
import json
import os
import pickle

import numpy as np
import pandas as pd
import tensorflow as tf

DATA_DIR = "资源包"
OUT_DIR = "提交资料"
SPLIT_DIR = os.path.join(OUT_DIR, "三段")
CLEAN_DIR = os.path.join(OUT_DIR, "叶片_128")
IMG_SIZE = 128
BATCH_SIZE = 8
SPRAY_LINE = 0.15
DISEASE_LABELS = ("early", "severe")

batch_dirs = sorted(glob.glob(os.path.join(OUT_DIR, "*月批次")))
if not batch_dirs:
    raise SystemExit("找不到 *月批次 目录，先把第 3 步跑完。")
BATCH_DIR = batch_dirs[0]
MODEL_PATH = os.path.join(BATCH_DIR, "leaf_cnn.h5")
REPORT_PATH = os.path.join(BATCH_DIR, "spray_report.json")

with open(os.path.join(BATCH_DIR, "label_map.pkl"), "rb") as f:
    class_names = pickle.load(f)
print("类别顺序：", class_names)

model = tf.keras.models.load_model(MODEL_PATH)

test_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(SPLIT_DIR, "test"),
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    class_names=class_names,
    shuffle=False,
)
test_loss, test_acc = model.evaluate(test_ds, verbose=0)
print("测试集准确率：%.4f" % test_acc)

full_ds = tf.keras.utils.image_dataset_from_directory(
    CLEAN_DIR,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    labels=None,           # 不带标签，只列文件
    class_names=None,      # labels=None 时不能传 class_names
    shuffle=False,
)
prob = model.predict(full_ds, verbose=0)
pred_df = pd.DataFrame({
    "file": [os.path.basename(p) for p in full_ds.file_paths],
    "pred": [class_names[i] for i in np.argmax(prob, axis=1)],
})

df = ____                                         # 填空9：读入巡检记录表
print("巡检记录读入 %d 条" % len(df))

____                                              # 填空10：去掉重复提交的记录
print("去重后 %d 条" % len(df))

merged = df.merge(pred_df, on="file", how="left")
merged["is_disease"] = merged["pred"].isin(DISEASE_LABELS)

by_plot = {}
for plot, group in merged.groupby("plot"):
    rate = float(group["is_disease"].mean())
    by_plot[plot] = {
        "images": int(len(group)),
        "disease_images": int(group["is_disease"].sum()),
        "disease_rate": round(rate, 4),
        "need_spray": bool(rate > SPRAY_LINE),
    }

disease_rate = float(merged["is_disease"].mean())
report = {
    "test_accuracy": round(float(test_acc), 4),
    "unique_records": int(len(df)),
    "total_images": int(len(merged)),
    "disease_rate": round(disease_rate, 4),
    "spray_line": SPRAY_LINE,
    "need_spray": bool(disease_rate > SPRAY_LINE),
    "by_plot": by_plot,
}

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    ____                                          # 填空11：把报告写进 JSON 文件

print("病叶率：%.2f%%，告警线 %.0f%%" % (disease_rate * 100, SPRAY_LINE * 100))
for plot in sorted(by_plot):
    item = by_plot[plot]
    print("  地块 %-4s 病叶率 %.2f%%  %s" % (
        plot, item["disease_rate"] * 100,
        "建议打药" if item["need_spray"] else "暂不处理"))
print("全园结论：%s" % ("建议整园打药" if report["need_spray"] else "暂不打药"))
print("报告已写入", REPORT_PATH)
