# -*- coding: utf-8 -*-
"""
题目 10：误差定位与报告 —— 阈值与 JSON 结果

运行：python 资源包/10-误差定位-阈值与报告.py（需先跑完题目 9）
填空：4 处。任务说明与预期结果见 题目.md，运行效果见 说明.txt。
"""
import json
import os

import pandas as pd

output_dir = os.path.join("提交资料", "题目10")
os.makedirs(output_dir, exist_ok=True)

# 填空1：读入上一步产出的误差表
res = pd.read_csv(os.path.join("提交资料", "题目9", "errors.csv"))  # 读题目9的产出目录，不是本题 output_dir
print("读入误差表：", len(res), "条")

mean_error = res["error"].mean()
std_error = res["error"].std()

# 填空2、填空3：判定误差异常的红线
alert_threshold = mean_error + std_error * 1.5

abnormal = res[res["error"] > alert_threshold].copy()
abnormal = abnormal.sort_values("error", ascending=False)

print("\n平均绝对误差：%.2f 元" % mean_error)
print("标准差：%.2f 元" % std_error)
print("阈值：%.2f 元" % alert_threshold)
print("超过阈值的样本：%d 条" % len(abnormal))
print(abnormal.head(5).to_string(index=False))

results = {
    "sample_count": int(len(res)),
    "mean_error": round(float(mean_error), 2),
    "std_error": round(float(std_error), 2),
    "alert_threshold": round(float(alert_threshold), 2),
    "abnormal_count": int(len(abnormal)),
}

with open(os.path.join(output_dir, "test_results.json"), "w", encoding="utf-8") as f:
    # 填空4：把结果写成 JSON 文件
    json.dump(results, f, indent=2)

print("\n已写入", os.path.join(output_dir, "test_results.json"))
