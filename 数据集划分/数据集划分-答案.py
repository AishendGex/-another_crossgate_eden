# os库，用于操作文件和文件夹（创建，删除，路径拼凑等等）
import os
# shutil这个库，用来复制文件
import shutil
# random库，用来随机打乱数据的顺序
import random
# 我们用来存放原始数据的文件夹在./data1，我们用来存放训练的数据在./train，我们用来存放测试的数据./test
image_path = '数据集划分/data'
train_path = '数据集划分/train'
test_path = '数据集划分/test'


# 重要：定义训练集和测试集比例 7:3
training_ratio = 0.7

# 创建训练和测试文件夹。train和test
os.makedirs(train_path,exist_ok=True)
if not os.path.exists(test_path):
    os.makedirs(test_path)

# 把原始数据读出来，放到变量image_files列表里面，
image_files = os.listdir(image_path)
# 把列表中的数据一个一个的读出来，只读图片数据。如果后缀名是.ipynb_checkpoints的，就不读，抛弃。
image_files = [x for x in image_files if x[-18:] !='.ipynb_checkpoints']
# 把读出来的图片随机打混
random.shuffle(image_files)



# 重点：计算训练集和测试集的分割点   假如有20张图片，那计算结果就是20*0.7 = 14
num_train = int(len(image_files) * training_ratio)
# 重点：数据的分割  ，也就是专业术语中的切片操作
# 从0-13分到train_files变量列表里面
train_files = image_files[:num_train]
# 从14到结尾分到test_files变量列表里面
test_files = image_files[num_train:]

# 把切片后的结果输出来
print(train_files)
print(test_files)

# 复制，把训练集和测试集放到对应的文件夹里面
for file in train_files:
    file_path_src = os.path.join(image_path, file)
    file_path = os.path.join(train_path, file)
    shutil.copy(file_path_src, file_path)
for file in test_files:
    file_path_src = os.path.join(image_path, file)
    file_path = os.path.join(test_path, file)
    shutil.copy(file_path_src, file_path)