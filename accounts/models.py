# models.py
from django.db import models
from django.contrib.auth.models import User  # 使用Django默认User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


# 基础抽象模型（所有模型继承，自动加时间戳）
class TimeStampedModel(models.Model):
    """基础抽象模型：添加创建/更新时间"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("创建时间"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("更新时间"))

    class Meta:
        abstract = True
        ordering = ['-updated_at']

# 角色模型（分离自用户，一个用户可拥有多个角色）
class Character(TimeStampedModel):
    """角色模型：存储游戏角色信息，与用户一对多关联"""
    # 关联Django默认User（一个用户可创建多个角色）
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="characters",
        verbose_name=_("所属用户"),
        db_index=True
    )
    # 角色核心信息
    nickname = models.CharField(max_length=50, verbose_name=_("角色昵称"), unique=True)
    # 阵营选择：科技侧/神秘侧
    CAMP_CHOICES = (
        ("tech", _("科技侧")),
        ("mystic", _("神秘侧")),
    )
    camp = models.CharField(
        max_length=10,
        choices=CAMP_CHOICES,
        default="tech",
        verbose_name=_("阵营"),
        db_index=True
    )
    # 天赋来源：先遣队/本地原生
    TALENT_SOURCE_CHOICES = (
        ("scout", _("希灵先遣队")),
        ("native", _("位面原生")),
    )
    talent_source = models.CharField(
        max_length=10,
        choices=TALENT_SOURCE_CHOICES,
        default="scout",
        verbose_name=_("天赋来源")
    )
    # 角色属性
    level = models.IntegerField(default=1, verbose_name=_("等级"))
    exp = models.IntegerField(default=0, verbose_name=_("经验值"))
    hp = models.IntegerField(default=100, verbose_name=_("当前生命值"))
    max_hp = models.IntegerField(default=100, verbose_name=_("最大生命值"))
    # 科技侧专属：干涉点（IP）
    ip = models.IntegerField(default=10, verbose_name=_("当前干涉点"))
    max_ip = models.IntegerField(default=10, verbose_name=_("最大干涉点"))
    # 神秘侧专属：魔力值（MP）
    mp = models.IntegerField(default=50, verbose_name=_("当前魔力值"))
    max_mp = models.IntegerField(default=50, verbose_name=_("最大魔力值"))
    # 位置关联
    current_map_id = models.CharField(
        max_length=30,
        default="start_01",
        verbose_name=_("当前地图ID"),
        db_index=True
    )
    # 是否为当前活跃角色
    is_active = models.BooleanField(default=False, verbose_name=_("是否当前活跃角色"))

    class Meta:
        verbose_name = _("游戏角色")
        verbose_name_plural = _("游戏角色")
        ordering = ['-level', 'nickname']
        constraints = [
            # 每个用户只能有一个活跃角色
            models.UniqueConstraint(
                fields=['user', 'is_active'],
                condition=models.Q(is_active=True),
                name='unique_active_character_per_user'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.nickname}（{self.get_camp_display()} Lv.{self.level}）"

    def clean(self):
        # 确保昵称唯一
        if Character.objects.filter(nickname=self.nickname).exclude(id=self.id).exists():
            raise ValidationError(_("该角色昵称已存在！"))
        # 确保每个用户只有一个活跃角色
        if self.is_active:
            active_chars = Character.objects.filter(user=self.user, is_active=True).exclude(id=self.id)
            if active_chars.exists():
                active_chars.update(is_active=False)

# 职业模型（无改动，仅关联Character）
class Profession(TimeStampedModel):
    """职业模型"""
    PRO_TYPE_CHOICES = (
        ("tech", _("科技侧")),
        ("mystic", _("神秘侧")),
    )
    PRO_NAME_CHOICES = (
        ("infantry", _("步兵")),
        ("soldier", _("士兵")),
        ("priest", _("传教士")),
        ("mage", _("魔法师")),
    )
    name = models.CharField(
        max_length=20,
        choices=PRO_NAME_CHOICES,
        unique=True,
        verbose_name=_("职业名称")
    )
    pro_type = models.CharField(
        max_length=10,
        choices=PRO_TYPE_CHOICES,
        verbose_name=_("职业阵营"),
        db_index=True
    )
    desc = models.TextField(verbose_name=_("职业描述"))
    str_growth = models.FloatField(default=1.0, verbose_name=_("力量成长"))
    dex_growth = models.FloatField(default=1.0, verbose_name=_("敏捷成长"))
    int_growth = models.FloatField(default=1.0, verbose_name=_("智力成长"))
    hp_growth = models.FloatField(default=1.0, verbose_name=_("生命值成长"))
    mp_ip_growth = models.FloatField(default=1.0, verbose_name=_("魔力/干涉点成长"))
    transfer_level = models.IntegerField(default=20, verbose_name=_("一转等级"))
    second_transfer_level = models.IntegerField(default=40, verbose_name=_("二转等级"))
    transfer_mission_id = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        verbose_name=_("一转任务ID")
    )
    second_transfer_mission_id = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        verbose_name=_("二转任务ID")
    )

    class Meta:
        verbose_name = _("职业")
        verbose_name_plural = _("职业")

    def __str__(self):
        return f"{self.get_pro_type_display()} - {self.get_name_display()}"

# 角色-职业关联（一个角色只能选一个职业）
class PlayerProfession(TimeStampedModel):
    """玩家角色-职业绑定关系"""
    character = models.OneToOneField(
        Character,  # 关联Character而非User
        on_delete=models.CASCADE,
        related_name="player_profession",
        verbose_name=_("角色"),
        db_index=True
    )
    profession = models.ForeignKey(
        Profession,
        on_delete=models.CASCADE,
        verbose_name=_("职业"),
        db_index=True
    )

    class Meta:
        verbose_name = _("角色-职业绑定")
        verbose_name_plural = _("角色-职业绑定")

    def __str__(self):
        return f"{self.character.nickname} - {self.profession.get_name_display()}"

# 背包/仓库/武器库模型（关联Character，替换原PlayerUser）
class PlayerBackpack(TimeStampedModel):
    character = models.OneToOneField(Character, on_delete=models.CASCADE, related_name="backpack", verbose_name=_("角色"))
    slot_count = models.IntegerField(default=20, verbose_name=_("背包格子数"))

    class Meta:
        verbose_name = _("角色背包")
        verbose_name_plural = _("角色背包")

class BackpackItem(TimeStampedModel):
    backpack = models.ForeignKey(PlayerBackpack, on_delete=models.CASCADE, related_name="items", verbose_name=_("所属背包"))
    item_id = models.CharField(max_length=30, verbose_name=_("物品ID"))
    item_name = models.CharField(max_length=50, verbose_name=_("物品名称"))
    count = models.IntegerField(default=1, verbose_name=_("数量"))
    slot_index = models.IntegerField(default=0, verbose_name=_("格子索引"))

    class Meta:
        verbose_name = _("背包物品")
        verbose_name_plural = _("背包物品")

class PlayerWarehouse(TimeStampedModel):
    character = models.OneToOneField(Character, on_delete=models.CASCADE, related_name="warehouse", verbose_name=_("角色"))
    slot_count = models.IntegerField(default=50, verbose_name=_("仓库格子数"))

    class Meta:
        verbose_name = _("角色仓库")
        verbose_name_plural = _("角色仓库")

class WarehouseItem(TimeStampedModel):
    warehouse = models.ForeignKey(PlayerWarehouse, on_delete=models.CASCADE, related_name="items", verbose_name=_("所属仓库"))
    item_id = models.CharField(max_length=30, verbose_name=_("物品ID"))
    item_name = models.CharField(max_length=50, verbose_name=_("物品名称"))
    count = models.IntegerField(default=1, verbose_name=_("数量"))
    slot_index = models.IntegerField(default=0, verbose_name=_("格子索引"))

class PlayerWeaponLibrary(TimeStampedModel):
    character = models.OneToOneField(Character, on_delete=models.CASCADE, related_name="weapon_library", verbose_name=_("角色"))
    # 科技侧武器库专属字段
    weapon_count = models.IntegerField(default=0, verbose_name=_("武器数量"))

    class Meta:
        verbose_name = _("角色武器库")
        verbose_name_plural = _("角色武器库")