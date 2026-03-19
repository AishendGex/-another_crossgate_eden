from django.db import models
from django.contrib.auth.models import AbstractUser


# ======================================
# 基础抽象模型（所有模型继承，自动加时间戳）
# ======================================
class TimeStampedModel(models.Model):
    """基础抽象模型：添加创建/更新时间"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        abstract = True  # 抽象模型，不生成数据表


# ======================================
# 核心：用户/角色模型（绑定Django自带用户系统）
# ======================================
class PlayerUser(AbstractUser):
    """玩家用户模型（替换Django默认User）"""
    # 阵营选择：科技侧/神秘侧
    CAMP_CHOICES = (
        ("tech", "科技侧"),
        ("mystic", "神秘侧"),
    )
    # 天赋来源：先遣队/本地原生
    TALENT_SOURCE_CHOICES = (
        ("scout", "希灵先遣队"),
        ("native", "位面原生"),
    )

    # 核心字段
    camp = models.CharField(max_length=10, choices=CAMP_CHOICES, default="tech", verbose_name="阵营")
    talent_source = models.CharField(max_length=10, choices=TALENT_SOURCE_CHOICES, default="scout",
                                     verbose_name="天赋来源")
    level = models.IntegerField(default=1, verbose_name="等级")
    exp = models.IntegerField(default=0, verbose_name="经验值")
    hp = models.IntegerField(default=100, verbose_name="当前生命值")
    max_hp = models.IntegerField(default=100, verbose_name="最大生命值")

    # 科技侧专属：干涉点（IP）
    ip = models.IntegerField(default=10, verbose_name="当前干涉点")
    max_ip = models.IntegerField(default=10, verbose_name="最大干涉点")

    # 神秘侧专属：魔力值（MP）
    mp = models.IntegerField(default=50, verbose_name="当前魔力值")
    max_mp = models.IntegerField(default=50, verbose_name="最大魔力值")

    # 位置关联（绑定world App的地图）
    current_map_id = models.CharField(max_length=30, default="start_01", verbose_name="当前地图ID")

    class Meta:
        verbose_name = "玩家角色"
        verbose_name_plural = "玩家角色"

    def __str__(self):
        return f"{self.username} - {self.get_camp_display()} - Lv.{self.level}"


# ======================================
# 职业模型（科技侧：步兵 | 神秘侧：士兵/传教/魔法师）
# ======================================
class Profession(TimeStampedModel):
    """职业模型"""
    # 职业类型：科技侧/神秘侧
    PRO_TYPE_CHOICES = (
        ("tech", "科技侧"),
        ("mystic", "神秘侧"),
    )
    # 具体职业列表
    PRO_NAME_CHOICES = (
        # 科技侧
        ("infantry", "步兵"),
        # 神秘侧
        ("soldier", "士兵"),
        ("priest", "传教士"),
        ("mage", "魔法师"),
    )

    name = models.CharField(max_length=20, choices=PRO_NAME_CHOICES, unique=True, verbose_name="职业名称")
    pro_type = models.CharField(max_length=10, choices=PRO_TYPE_CHOICES, verbose_name="职业阵营")
    desc = models.TextField(verbose_name="职业描述")

    # 成长系数（每级提升的属性比例）
    str_growth = models.FloatField(default=1.0, verbose_name="力量成长")
    dex_growth = models.FloatField(default=1.0, verbose_name="敏捷成长")
    int_growth = models.FloatField(default=1.0, verbose_name="智力成长")
    hp_growth = models.FloatField(default=1.0, verbose_name="生命值成长")
    mp_ip_growth = models.FloatField(default=1.0, verbose_name="魔力/干涉点成长")

    # 转职相关
    transfer_level = models.IntegerField(default=20, verbose_name="一转等级")
    second_transfer_level = models.IntegerField(default=40, verbose_name="二转等级")
    transfer_mission_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="一转任务ID")
    second_transfer_mission_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="二转任务ID")

    class Meta:
        verbose_name = "职业"
        verbose_name_plural = "职业"

    def __str__(self):
        return f"{self.get_pro_type_display()} - {self.get_name_display()}"


# ======================================
# 角色-职业关联（一个角色只能选一个职业）
# ======================================
class PlayerProfession(TimeStampedModel):
    """玩家-职业绑定关系"""
    player = models.OneToOneField(PlayerUser, on_delete=models.CASCADE, related_name="player_profession",
                                  verbose_name="玩家")
    profession = models.ForeignKey(Profession, on_delete=models.CASCADE, verbose_name="职业")
    is_transfer = models.BooleanField(default=False, verbose_name="是否一转")
    is_second_transfer = models.BooleanField(default=False, verbose_name="是否二转")
    skill_points = models.IntegerField(default=0, verbose_name="技能点数")

    class Meta:
        verbose_name = "玩家职业"
        verbose_name_plural = "玩家职业"

    def __str__(self):
        return f"{self.player.username} - {self.profession.get_name_display()}"


# ======================================
# 步兵专属：武器库模型（科技侧核心）
# ======================================
class TechWeapon(TimeStampedModel):
    """科技侧-步兵武器模型"""
    name = models.CharField(max_length=50, verbose_name="武器名称")
    desc = models.TextField(verbose_name="武器描述")
    ip_cost = models.IntegerField(default=2, verbose_name="使用消耗干涉点")
    attack = models.IntegerField(default=10, verbose_name="攻击力")
    unlock_level = models.IntegerField(default=1, verbose_name="解锁等级")
    profession_limit = models.CharField(max_length=20, default="infantry", verbose_name="职业限制")

    class Meta:
        verbose_name = "步兵武器"
        verbose_name_plural = "步兵武器"

    def __str__(self):
        return self.name


# ======================================
# 玩家武器库（步兵解锁的武器）
# ======================================
class PlayerWeaponLibrary(TimeStampedModel):
    """玩家-步兵武器关联"""
    player = models.ForeignKey(PlayerUser, on_delete=models.CASCADE, related_name="weapon_library", verbose_name="玩家")
    weapon = models.ForeignKey(TechWeapon, on_delete=models.CASCADE, verbose_name="武器")
    is_unlocked = models.BooleanField(default=True, verbose_name="是否解锁")
    is_equipped = models.BooleanField(default=False, verbose_name="是否装备")

    class Meta:
        verbose_name = "玩家武器库"
        verbose_name_plural = "玩家武器库"
        unique_together = ("player", "weapon")  # 一个玩家只能解锁一次同一武器

    def __str__(self):
        return f"{self.player.username} - {self.weapon.name}"

# ======================================
# 通用：物品基础模型（神秘侧核心）
# ======================================
class Item(TimeStampedModel):
    """神秘侧物品基础模型（道具/装备/消耗品）"""
    # 物品类型
    ITEM_TYPE_CHOICES = (
        ("prop", "普通道具"),
        ("equipment", "装备"),
        ("consumable", "消耗品"),
        ("material", "材料"),
        ("mission", "任务物品"),
    )
    # 阵营限制
    CAMP_LIMIT_CHOICES = (
        ("all", "通用"),
        ("mystic", "仅神秘侧"),
        ("tech", "仅科技侧"),
    )

    name = models.CharField(max_length=50, verbose_name="物品名称")
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES, verbose_name="物品类型")
    camp_limit = models.CharField(max_length=10, choices=CAMP_LIMIT_CHOICES, default="all", verbose_name="阵营限制")
    desc = models.TextField(verbose_name="物品描述")
    icon = models.CharField(max_length=100, null=True, blank=True, verbose_name="物品图标（路径/标识）")
    # 基础属性（装备专用）
    attack_bonus = models.IntegerField(default=0, verbose_name="攻击加成")
    defense_bonus = models.IntegerField(default=0, verbose_name="防御加成")
    mp_bonus = models.IntegerField(default=0, verbose_name="魔力加成")
    # 消耗品效果（消耗品专用）
    hp_recover = models.IntegerField(default=0, verbose_name="生命值恢复")
    mp_recover = models.IntegerField(default=0, verbose_name="魔力值恢复")
    # 通用属性
    stack_limit = models.IntegerField(default=99, verbose_name="堆叠上限")  # 最多叠99个
    weight = models.FloatField(default=0.1, verbose_name="物品重量")  # 背包负重计算

    class Meta:
        verbose_name = "物品"
        verbose_name_plural = "物品"

    def __str__(self):
        return f"{self.get_item_type_display()} - {self.name}"

# ======================================
# 神秘侧：玩家背包（核心）
# ======================================
class PlayerBackpack(TimeStampedModel):
    """神秘侧玩家背包"""
    player = models.OneToOneField(PlayerUser, on_delete=models.CASCADE, related_name="backpack", verbose_name="玩家")
    total_slots = models.IntegerField(default=20, verbose_name="背包总格子数")  # 初始20格
    used_slots = models.IntegerField(default=0, verbose_name="已用格子数")
    max_weight = models.FloatField(default=50.0, verbose_name="背包最大负重")
    current_weight = models.FloatField(default=0.0, verbose_name="当前负重")

    # 扩展：背包扩容关联任务/道具
    expand_mission_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="扩容任务ID")
    expand_item_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="扩容道具ID")

    class Meta:
        verbose_name = "玩家背包"
        verbose_name_plural = "玩家背包"

    def __str__(self):
        return f"{self.player.username} 的背包 - {self.used_slots}/{self.total_slots} 格"

# ======================================
# 神秘侧：背包物品（格子内的物品）
# ======================================
class BackpackItem(TimeStampedModel):
    """背包内的物品（单格）"""
    backpack = models.ForeignKey(PlayerBackpack, on_delete=models.CASCADE, related_name="backpack_items", verbose_name="所属背包")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, verbose_name="物品")
    quantity = models.IntegerField(default=1, verbose_name="物品数量")
    slot_index = models.IntegerField(verbose_name="格子索引")  # 第几个格子（0-19）
    is_equipped = models.BooleanField(default=False, verbose_name="是否装备（仅装备类）")

    class Meta:
        verbose_name = "背包物品"
        verbose_name_plural = "背包物品"
        unique_together = ("backpack", "slot_index")  # 一个格子只能放一个物品（可堆叠）

    def __str__(self):
        return f"格子{self.slot_index} - {self.item.name} x {self.quantity}"

# ======================================
# 神秘侧：玩家仓库（核心）
# ======================================
class PlayerWarehouse(TimeStampedModel):
    """神秘侧玩家仓库（非随身，需到指定地图使用）"""
    player = models.OneToOneField(PlayerUser, on_delete=models.CASCADE, related_name="warehouse", verbose_name="玩家")
    total_slots = models.IntegerField(default=50, verbose_name="仓库总格子数")  # 初始50格
    used_slots = models.IntegerField(default=0, verbose_name="已用格子数")
    # 仓库关联地图（绑定world App的地图）
    bind_map_id = models.CharField(max_length=30, default="city_01", verbose_name="绑定仓库地图ID")
    # 扩展：仓库扩容
    expand_mission_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="扩容任务ID")
    expand_item_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="扩容道具ID")

    class Meta:
        verbose_name = "玩家仓库"
        verbose_name_plural = "玩家仓库"

    def __str__(self):
        return f"{self.player.username} 的仓库 - {self.used_slots}/{self.total_slots} 格"

# ======================================
# 神秘侧：仓库物品
# ======================================
class WarehouseItem(TimeStampedModel):
    """仓库内的物品"""
    warehouse = models.ForeignKey(PlayerWarehouse, on_delete=models.CASCADE, related_name="warehouse_items", verbose_name="所属仓库")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, verbose_name="物品")
    quantity = models.IntegerField(default=1, verbose_name="物品数量")
    slot_index = models.IntegerField(verbose_name="格子索引")  # 仓库格子索引

    class Meta:
        verbose_name = "仓库物品"
        verbose_name_plural = "仓库物品"
        unique_together = ("warehouse", "slot_index")

    def __str__(self):
        return f"仓库格子{self.slot_index} - {self.item.name} x {self.quantity}"