# -*- coding: utf-8 -*-
"""
场景三 第 4 步：预警名单与报告

数据：提交资料/清洗后.csv、提交资料/预警模型/models.pkl（由前几步生成）
运行：python 资源包/step4-预警名单与报告.py
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。

模型给的是概率，不是「会坏 / 不会坏」。班组每天只排得开几条巡检，
所以按概率从高到低取前几条；另外振动超过红线的一律拉出来人工复核。
"""
import json
import os
import pickle

import pandas as pd

OUT_DIR = "提交资料"
BATCH_DIR = os.path.join(OUT_DIR, "预警模型")
REPORT_PATH = os.path.join(BATCH_DIR, "warning_report.json")

FEATURES = ["vibration", "temperature", "rotate_speed", "pressure", "load", "vib_dev"]

df = pd.read_csv(os.path.join(OUT_DIR, "清洗后.csv"))
with open(os.path.join(BATCH_DIR, "models.pkl"), "rb") as f:
    models = pickle.load(f)

forest = models["forest"]
df["failure_prob"] = forest.predict_proba(df[FEATURES])[:, 1]

print("预测完毕：", len(df), "条记录")
print("概率范围：%.4f ~ %.4f" % (float(df["failure_prob"].min()), float(df["failure_prob"].max())))

# 填空1：振动报警的红线
vib_line = df["vibration"].mean() + 2 * df["vibration"].std()

over = df[df["vibration"] > vib_line]
print("振动红线 %.2f，超线 %d 条" % (float(vib_line), len(over)))

# 填空2、填空3：故障概率最高的 5 条
top5 = sorted(df[["device_id", "date", "failure_prob"]].to_dict("records"),
              key=lambda r: r["failure_prob"], reverse=True)[:5]

report = {
    "rows": int(len(df)),
    "fail_rate": round(float(df["failure_next_day"].mean()), 4),
    "vibration_line": round(float(vib_line), 2),
    "over_line_count": int(len(over)),
    "over_line": [
        {"device_id": r["device_id"], "date": r["date"], "vibration": round(float(r["vibration"]), 2)}
        for r in over.to_dict("records")
    ],
    "top5": [
        {"device_id": r["device_id"], "date": r["date"], "prob": round(float(r["failure_prob"]), 4)}
        for r in top5
    ],
}

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    # 填空4：把报告写成 JSON 文件
    json.dump(report, f, ensure_ascii=False, indent=2)

print("已写入", REPORT_PATH)
