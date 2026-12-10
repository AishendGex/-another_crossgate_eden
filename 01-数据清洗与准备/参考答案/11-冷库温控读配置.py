# -*- coding: utf-8 -*-
"""
题目 11：冷库温控 —— 从配置文件读出报警上限

【任务】
城北仓的冷库分三个温区：冻库、冷藏、常温。设备科把三个温区的报警上限
维护在一份 JSON 配置文件里，换季时只改文件，不动脚本。
要求：
    1. 配置文件的路径写成顶部一个变量
    2. 打开文件，把里面的内容读成字典
    3. 打印站点名和三条上限，再打印最严的一条

【填空】共 2 处。
【期望结果】
    站点： 城北仓
    冻库上限： -12 ℃
    冷藏上限： 6 ℃
    常温上限： 22 ℃
    最严的一条： -12 ℃
    配置项数量： 4
"""
import json

# 填空1：配置文件的相对路径
CONFIG_PATH = "资源包/冷库温控/temp_config.json"

# 配置文件由设备科维护，脚本只读不改
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    # 填空2：把文件内容读成字典
    config = json.load(f)

print("站点：", config["site"])
print("冻库上限：", config["frozen_upper"], "℃")
print("冷藏上限：", config["chilled_upper"], "℃")
print("常温上限：", config["ambient_upper"], "℃")

limits = [config["frozen_upper"], config["chilled_upper"], config["ambient_upper"]]
print("最严的一条：", min(limits), "℃")
print("配置项数量：", len(config))
