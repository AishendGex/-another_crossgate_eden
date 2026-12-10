# 实训 NLP 离线环境

Python 解释器：`/opt/exam-venv/bin/python`。Notebook 选择 **Python（CPU 培训环境）** / `exam-cpu`，不需要自行 pip 安装。

预装 `nltk==3.8.1`、`transformers==4.39.3` 及其缺失依赖；原镜像依赖版本保持不变。预置 NLTK stopwords 和 DistilBERT 官方分词器、PyTorch safetensors 权重，固定模型修订 `12040accade4e8a0f71eabdb258fecc2e7e948be`。支持 CPU 推理与训练。

```python
from nltk.corpus import stopwords
from transformers import AutoTokenizer, AutoModel
import torch

print(stopwords.words('english')[:10])
tokenizer = AutoTokenizer.from_pretrained('distilbert-base-uncased', local_files_only=True)
model = AutoModel.from_pretrained('distilbert-base-uncased', local_files_only=True)
inputs = tokenizer('We are learning natural language processing.', return_tensors='pt')
with torch.no_grad():
    output = model(**inputs)
print(output.last_hidden_state.shape)
```

也支持 `distilbert/distilbert-base-uncased`，或直接从 `/opt/models/distilbert-base-uncased` 加载。共享缓存位于 `/opt/inpei-nlp/hub`，语料位于 `/usr/local/share/nltk_data`；学生不需要重复下载。模型输出和微调结果保存到自己的 `/config/workspace`。

默认设置 `HF_HUB_OFFLINE=1`、`TRANSFORMERS_OFFLINE=1`。需要联网下载其他模型时，先在新 Python / Notebook 进程启动前将两者设为 `0`，并将 `HF_HUB_CACHE` 指向自己的可写目录，例如 `/config/.cache/huggingface/hub`。此处提供的是 PyTorch 权重；未提供 TensorFlow DistilBERT 权重或对旧版 Transformers 与 Keras 3 的适配。

管理员在实训主机构建：

```bash
python3 acquire.py
DOCKER_BUILDKIT=1 docker build --platform linux/amd64 --progress=plain \
  -t inpei-ailab-ide/python:v3.1-candidate .
```

`assets.lock.json` 包含官方来源、版本与 SHA256。构建只离线安装这 7 个新增包，不解析或升级已有依赖。发布前须在独立 `--network none` 容器以学生 UID 验证 `verify.py` 的 `inference`、`training`、`notebook` 模式，并运行继承的 `/opt/exam-build/verify.py`。不在本地启动 Docker，不修改考试服务器。
