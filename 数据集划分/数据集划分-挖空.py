import os
import shutil
import random

# 定义图像文件夹路径和输出文件夹路径
image_path = <1>
train_path = './train'  # 根据实际路径调整
test_path = './test'   # 根据实际路径调整

# 定义训练集和测试集比例 7:3
training_ratio = <2>

# 创建训练和测试文件夹
os.makedirs(train_path, exist_ok=True)
if not os.path.exists(test_path):
    <3>
image_files = os.listdir(<4>)
image_files = [x for x in image_files
               if x[-18:] != '.ipynb_checkpoints']
random.shuffle(image_files)

# 计算训练集和测试集的分割点
num_train = <5>

train_files = <6>
test_files = <7>

print(train_files)
print(test_files)
