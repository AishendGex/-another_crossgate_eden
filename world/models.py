from django.db import models

# ======================================
# 基础抽象模型（复用accounts的TimeStampedModel，也可单独写）
# ======================================
class TimeStampedModel(models.Model):
    """基础抽象模型：创建/更新时间"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        abstract = True

# ======================================
# 核心：地图模型（3张核心地图）
# ======================================
class Map(TimeStampedModel):
    """地图模型"""
    # 地图类型
    MAP_TYPE_CHOICES = (
        ("birth", "新手出生地"),
        ("intro", "背景介绍区"),
        ("battle", "战斗地图"),
        ("city", "主城/功能区"),
        ("unavailable", "未开放区域"),
    )

    # 地图核心信息
    map_id = models.CharField(max_length=30, unique=True, verbose_name="地图ID")  # 唯一标识
    name = models.CharField(max_length=50, verbose_name="地图名称")
    map_type = models.CharField(max_length=20, choices=MAP_TYPE_CHOICES, verbose_name="地图类型")
    desc = models.TextField(verbose_name="地图描述")
    # 地图状态（是否开放）
    is_open = models.BooleanField(default=True, verbose_name="是否开放")
    # 关联信息
    npc_ids = models.CharField(max_length=100, null=True, blank=True, verbose_name="NPC ID列表（逗号分隔）")
    enemy_ids = models.CharField(max_length=100, null=True, blank=True, verbose_name="敌人ID列表（逗号分隔）")

    class Meta:
        verbose_name = "地图"
        verbose_name_plural = "地图"

    def __str__(self):
        return f"{self.name} ({self.map_id})"

# ======================================
# 核心：WARP传送点模型（传送规则）
# ======================================
class Warp(TimeStampedModel):
    """传送点模型"""
    # 传送状态
    WARP_STATUS_CHOICES = (
        ("normal", "正常可用"),
        ("construction", "施工中（不可用）"),
        ("locked", "未解锁"),
    )

    # 传送点核心信息
    warp_id = models.CharField(max_length=30, unique=True, verbose_name="传送点ID")
    name = models.CharField(max_length=50, verbose_name="传送点名称")
    # 关联地图
    from_map_id = models.ForeignKey(Map, on_delete=models.CASCADE, related_name="out_warps", verbose_name="出发地图")
    to_map_id = models.ForeignKey(Map, on_delete=models.CASCADE, related_name="in_warps", verbose_name="到达地图")
    # 传送状态+提示语
    status = models.CharField(max_length=20, choices=WARP_STATUS_CHOICES, default="normal", verbose_name="传送状态")
    tip_text = models.CharField(max_length=200, null=True, blank=True, verbose_name="传送提示语")
    # 解锁条件
    unlock_level = models.IntegerField(default=1, verbose_name="解锁等级")
    unlock_mission_id = models.CharField(max_length=30, null=True, blank=True, verbose_name="解锁任务ID")

    class Meta:
        verbose_name = "传送点"
        verbose_name_plural = "传送点"

    def __str__(self):
        return f"{self.name} ({self.from_map_id.name} → {self.to_map_id.name})"

# ======================================
# NPC模型（降临地专属NPC）
# ======================================
class NPC(TimeStampedModel):
    """NPC模型（降临地新手引导NPC）"""
    npc_id = models.CharField(max_length=30, unique=True, verbose_name="NPC ID")
    name = models.CharField(max_length=50, verbose_name="NPC名称")
    map_id = models.ForeignKey(Map, on_delete=models.CASCADE, verbose_name="所在地图")
    dialogue = models.TextField(verbose_name="对话内容")
    # 交互类型（暂时只做“对话”）
    INTERACT_TYPE_CHOICES = (
        ("talk", "仅对话"),
        ("mission", "接取任务"),
        ("shop", "商店"),
    )
    interact_type = models.CharField(max_length=20, choices=INTERACT_TYPE_CHOICES, default="talk", verbose_name="交互类型")

    class Meta:
        verbose_name = "NPC"
        verbose_name_plural = "NPC"

    def __str__(self):
        return f"{self.name}（{self.map_id.name}）"