from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


# ======================================
# 基础抽象模型（所有模型继承，自动加时间戳）
# ======================================
class TimeStampedModel(models.Model):
    """基础抽象模型：添加创建/更新时间"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("创建时间"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("更新时间"))

    class Meta:
        abstract = True  # 抽象模型，不生成数据表
        ordering = ['-updated_at']  # 默认按更新时间倒序


# ======================================
# 核心：用户/角色模型（绑定Django自带用户系统）
# ======================================
class PlayerUser(AbstractUser):
    """玩家用户模型（替换Django默认User）"""
    # 阵营选择：科技侧/神秘侧
    CAMP_CHOICES = (
        ("tech", _("科技侧")),
        ("mystic", _("神秘侧")),
    )
    # 天赋来源：先遣队/本地原生
    TALENT_SOURCE_CHOICES = (
        ("scout", _("希灵先遣队")),
        ("native", _("位面原生")),
    )

    # 核心字段
    camp = models.CharField(
        max_length=10, 
        choices=CAMP_CHOICES, 
        default="tech", 
        verbose_name=_("阵营"),
        db_index=True  # 加索引，优化查询
    )
    talent_source = models.CharField(
        max_length=10, 
        choices=TALENT_SOURCE_CHOICES, 
        default="scout",
        verbose_name=_("天赋来源")
    )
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

    # 位置关联（绑定world App的地图）
    current_map_id = models.CharField(
        max_length=30, 
        default="start_01", 
        verbose_name=_("当前地图ID"),
        db_index=True
    )

    class Meta:
        verbose_name = _("玩家角色")
        verbose_name_plural = _("玩家角色")
        ordering = ['-level', 'username']  # 默认按等级倒序、用户名正序

    def __str__(self):
        return f"{self.username} - {self.get_camp_display()} - Lv.{self.level}"


# ======================================
# 职业模型（科技侧：步兵 | 神秘侧：士兵/传教/魔法师）
# ======================================
class Profession(TimeStampedModel):
    """职业模型"""
    # 职业类型：科技侧/神秘侧
    PRO_TYPE_CHOICES = (
        ("tech", _("科技侧")),
        ("mystic", _("神秘侧")),
    )
    # 具体职业列表
    PRO_NAME_CHOICES = (
        # 科技侧
        ("infantry", _("步兵")),
        # 神秘侧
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

    # 成长系数（每级提升的属性比例）
    str_growth = models.FloatField(default=1.0, verbose_name=_("力量成长"))
    dex_growth = models.FloatField(default=1.0, verbose_name=_("敏捷成长"))
    int_growth = models.FloatField(default=1.0, verbose_name=_("智力成长"))
    hp_growth = models.FloatField(default=1.0, verbose_name=_("生命值成长"))
    mp_ip_growth = models.FloatField(default=1.0, verbose_name=_("魔力/干涉点成长"))

    # 转职相关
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


# ======================================
# 角色-职业关联（一个角色只能选一个职业）
# ======================================
class PlayerProfession(TimeStampedModel):
    """玩家-职业绑定关系"""
    player = models.OneToOneField(
        PlayerUser, 
        on_delete=models.CASCADE, 
        related_name="player_profession",
        verbose_name=_("玩家"),
        db_index=True
    )
    profession = models.ForeignKey(
        Profession, 
        on_delete=models.CASCADE, 
        verbose_name=_("职业"),
        db_index=True
    )
    is_transfer = models.BooleanField(default=False, verbose_name=_("是否一转"))
    is_second_transfer = models.BooleanField(default=False, verbose_name=_("是否二转"))
    skill_points = models.IntegerField(default=0, verbose_name=_("技能点数"))

    class Meta:
        verbose_name = _("玩家职业")
        verbose_name_plural = _("玩家职业")
        constraints = [
            # 约束：玩家阵营必须和职业阵营匹配
            models.CheckConstraint(
                check=models.Q(player__camp=models.F('profession__pro_type')),
                name='player_profession_camp_match'
            )
        ]

    def __str__(self):
        return f"{self.player.username} - {self.profession.get_name_display()}"

    def clean(self):
        """自定义校验：阵营与职业必须匹配"""
        if self.player.camp != self.profession.pro_type:
            raise ValidationError(_("玩家阵营与职业阵营不匹配！"))


# ======================================
# 步兵专属：武器库模型（科技侧核心）
# ======================================
class TechWeapon(TimeStampedModel):
    """科技侧-步兵武器模型"""
    name = models.CharField(max_length=50, verbose_name=_("武器名称"))
    desc = models.TextField(verbose_name=_("武器描述"))
    ip_cost = models.IntegerField(default=2, verbose_name=_("使用消耗干涉点"))
    attack = models.IntegerField(default=10, verbose_name=_("攻击力"))
    unlock_level = models.IntegerField(default=1, verbose_name=_("解锁等级"))
    # 改为关联 Profession 模型，而非硬编码
    profession_limit = models.ForeignKey(
        Profession, 
        on_delete=models.CASCADE,
        limit_choices_to={'name': 'infantry'},  # 只显示步兵职业
        verbose_name=_("职业限制")
    )

    class Meta:
        verbose_name = _("步兵武器")
        verbose_name_plural = _("步兵武器")

    def __str__(self):
        return self.name


# ======================================
# 玩家武器库（步兵解锁的武器）
# ======================================
class PlayerWeaponLibrary(TimeStampedModel):
    """玩家-步兵武器关联"""
    player = models.ForeignKey(
        PlayerUser, 
        on_delete=models.CASCADE, 
        related_name="weapon_library", 
        verbose_name=_("玩家"),
        db_index=True
    )
    weapon = models.ForeignKey(
        TechWeapon, 
        on_delete=models.CASCADE, 
        verbose_name=_("武器"),
        db_index=True
    )
    is_unlocked = models.BooleanField(default=True, verbose_name=_("是否解锁"))
    is_equipped = models.BooleanField(default=False, verbose_name=_("是否装备"))

    class Meta:
        verbose_name = _("玩家武器库")
        verbose_name_plural = _("玩家武器库")
        unique_together = ("player", "weapon")  # 一个玩家只能解锁一次同一武器
        constraints = [
            # 约束：只有科技侧玩家能绑定武器
            models.CheckConstraint(
                check=models.Q(player__camp='tech'),
                name='weapon_library_tech_only'
            )
        ]

    def __str__(self):
        return f"{self.player.username} - {self.weapon.name}"

    def clean(self):
        """自定义校验：只有科技侧玩家能解锁武器"""
        if self.player.camp != 'tech':
            raise ValidationError(_("只有科技侧玩家能解锁步兵武器！"))


# ======================================
# 通用：物品基础模型（神秘侧核心）
# ======================================
class Item(TimeStampedModel):
    """神秘侧物品基础模型（道具/装备/消耗品）"""
    # 物品类型
    ITEM_TYPE_CHOICES = (
        ("prop", _("普通道具")),
        ("equipment", _("装备")),
        ("consumable", _("消耗品")),
        ("material", _("材料")),
        ("mission", _("任务物品")),
    )
    # 阵营限制
    CAMP_LIMIT_CHOICES = (
        ("all", _("通用")),
        ("mystic", _("仅神秘侧")),
        ("tech", _("仅科技侧")),
    )

    name = models.CharField(max_length=50, verbose_name=_("物品名称"))
    item_type = models.CharField(
        max_length=20, 
        choices=ITEM_TYPE_CHOICES, 
        verbose_name=_("物品类型"),
        db_index=True
    )
    camp_limit = models.CharField(
        max_length=10, 
        choices=CAMP_LIMIT_CHOICES, 
        default="all", 
        verbose_name=_("阵营限制")
    )
    desc = models.TextField(verbose_name=_("物品描述"))
    icon = models.CharField(
        max_length=100, 
        null=True, 
        blank=True, 
        verbose_name=_("物品图标（路径/标识）")
    )
    # 基础属性（装备专用）
    attack_bonus = models.IntegerField(default=0, verbose_name=_("攻击加成"))
    defense_bonus = models.IntegerField(default=0, verbose_name=_("防御加成"))
    mp_bonus = models.IntegerField(default=0, verbose_name=_("魔力加成"))
    ip_bonus = models.IntegerField(default=0, verbose_name=_("干涉点加成"))  # 新增：适配科技侧

    # 消耗品效果（消耗品专用）
    hp_recover = models.IntegerField(default=0, verbose_name=_("生命值恢复"))
    mp_recover = models.IntegerField(default=0, verbose_name=_("魔力值恢复"))
    ip_recover = models.IntegerField(default=0, verbose_name=_("干涉点恢复"))  # 新增：适配科技侧

    # 通用属性
    stack_limit = models.IntegerField(
        default=99, 
        verbose_name=_("堆叠上限"),
        validators=[models.MinValueValidator(1)]  # 堆叠上限至少为1
    )
    weight = models.FloatField(
        default=0.1, 
        verbose_name=_("物品重量"),
        validators=[models.MinValueValidator(0.0)]  # 重量不能为负
    )

    class Meta:
        verbose_name = _("物品")
        verbose_name_plural = _("物品")

    def __str__(self):
        return f"{self.get_item_type_display()} - {self.name}"


# ======================================
# 神秘侧：玩家背包（核心）
# ======================================
class PlayerBackpack(TimeStampedModel):
    """神秘侧玩家背包"""
    player = models.OneToOneField(
        PlayerUser, 
        on_delete=models.CASCADE, 
        related_name="backpack", 
        verbose_name=_("玩家"),
        db_index=True
    )
    total_slots = models.IntegerField(
        default=20, 
        verbose_name=_("背包总格子数"),
        validators=[models.MinValueValidator(1)]
    )
    used_slots = models.IntegerField(
        default=0, 
        verbose_name=_("已用格子数"),
        validators=[models.MinValueValidator(0)]
    )
    max_weight = models.FloatField(
        default=50.0, 
        verbose_name=_("背包最大负重"),
        validators=[models.MinValueValidator(0.0)]
    )
    current_weight = models.FloatField(
        default=0.0, 
        verbose_name=_("当前负重"),
        validators=[models.MinValueValidator(0.0)]
    )

    # 扩展：背包扩容关联任务/道具
    expand_mission_id = models.CharField(
        max_length=30, 
        null=True, 
        blank=True, 
        verbose_name=_("扩容任务ID")
    )
    expand_item_id = models.CharField(
        max_length=30, 
        null=True, 
        blank=True, 
        verbose_name=_("扩容道具ID")
    )

    class Meta:
        verbose_name = _("玩家背包")
        verbose_name_plural = _("玩家背包")
        constraints = [
            # 已用格子数不能超过总格子数
            models.CheckConstraint(
                check=models.Q(used_slots__lte=models.F('total_slots')),
                name='backpack_used_slots_limit'
            ),
            # 当前负重不能超过最大负重
            models.CheckConstraint(
                check=models.Q(current_weight__lte=models.F('max_weight')),
                name='backpack_weight_limit'
            )
        ]

    def __str__(self):
        return f"{self.player.username} 的背包 - {self.used_slots}/{self.total_slots} 格"

    def clean(self):
        """自定义校验：已用格子数和负重不能超限"""
        if self.used_slots > self.total_slots:
            raise ValidationError(_("已用格子数不能超过总格子数！"))
        if self.current_weight > self.max_weight:
            raise ValidationError(_("当前负重不能超过最大负重！"))


# ======================================
# 神秘侧：背包物品（格子内的物品）
# ======================================
class BackpackItem(TimeStampedModel):
    """背包内的物品（单格）"""
    backpack = models.ForeignKey(
        PlayerBackpack, 
        on_delete=models.CASCADE, 
        related_name="backpack_items", 
        verbose_name=_("所属背包"),
        db_index=True
    )
    item = models.ForeignKey(
        Item, 
        on_delete=models.CASCADE, 
        verbose_name=_("物品"),
        db_index=True
    )
    quantity = models.IntegerField(
        default=1, 
        verbose_name=_("物品数量"),
        validators=[models.MinValueValidator(1)]
    )
    slot_index = models.IntegerField(verbose_name=_("格子索引"))
    is_equipped = models.BooleanField(default=False, verbose_name=_("是否装备（仅装备类）"))

    class Meta:
        verbose_name = _("背包物品")
        verbose_name_plural = _("背包物品")
        unique_together = ("backpack", "slot_index")  # 一个格子只能放一个物品（可堆叠）
        constraints = [
            # 格子索引必须在 0 到 总格子数-1 范围内
            models.CheckConstraint(
                check=models.Q(slot_index__gte=0) & models.Q(slot_index__lt=models.F('backpack__total_slots')),
                name='backpack_item_slot_index_limit'
            ),
            # 物品数量不能超过堆叠上限
            models.CheckConstraint(
                check=models.Q(quantity__lte=models.F('item__stack_limit')),
                name='backpack_item_quantity_limit'
            )
        ]

    def __str__(self):
        return f"格子{self.slot_index} - {self.item.name} x {self.quantity}"

    def clean(self):
        """自定义校验：格子索引和物品数量"""
        # 校验格子索引
        if self.slot_index < 0 or self.slot_index >= self.backpack.total_slots:
            raise ValidationError(_(f"格子索引必须在 0 到 {self.backpack.total_slots-1} 之间！"))
        # 校验物品数量
        if self.quantity > self.item.stack_limit:
            raise ValidationError(_(f"物品数量不能超过堆叠上限 {self.item.stack_limit}！"))
        # 校验物品阵营限制
        if self.item.camp_limit != 'all' and self.item.camp_limit != self.backpack.player.camp:
            raise ValidationError(_("该物品仅限%s玩家使用！") % self.item.get_camp_limit_display())


# ======================================
# 神秘侧：玩家仓库（核心）
# ======================================
class PlayerWarehouse(TimeStampedModel):
    """神秘侧玩家仓库（非随身，需到指定地图使用）"""
    player = models.OneToOneField(
        PlayerUser, 
        on_delete=models.CASCADE, 
        related_name="warehouse", 
        verbose_name=_("玩家"),
        db_index=True
    )
    total_slots = models.IntegerField(
        default=50, 
        verbose_name=_("仓库总格子数"),
        validators=[models.MinValueValidator(1)]
    )
    used_slots = models.IntegerField(
        default=0, 
        verbose_name=_("已用格子数"),
        validators=[models.MinValueValidator(0)]
    )
    # 仓库关联地图（绑定world App的地图）
    bind_map_id = models.CharField(
        max_length=30, 
        default="city_01", 
        verbose_name=_("绑定仓库地图ID"),
        db_index=True
    )
    # 扩展：仓库扩容
    expand_mission_id = models.CharField(
        max_length=30, 
        null=True, 
        blank=True, 
        verbose_name=_("扩容任务ID")
    )
    expand_item_id = models.CharField(
        max_length=30, 
        null=True, 
        blank=True, 
        verbose_name=_("扩容道具ID")
    )

    class Meta:
        verbose_name = _("玩家仓库")
        verbose_name_plural = _("玩家仓库")
        constraints = [
            # 已用格子数不能超过总格子数
            models.CheckConstraint(
                check=models.Q(used_slots__lte=models.F('total_slots')),
                name='warehouse_used_slots_limit'
            )
        ]

    def __str__(self):
        return f"{self.player.username} 的仓库 - {self.used_slots}/{self.total_slots} 格"

    def clean(self):
        """自定义校验：已用格子数不能超限"""
        if self.used_slots > self.total_slots:
            raise ValidationError(_("已用格子数不能超过总格子数！"))


# ======================================
# 神秘侧：仓库物品
# ======================================
class WarehouseItem(TimeStampedModel):
    """仓库内的物品"""
    warehouse = models.ForeignKey(
        PlayerWarehouse, 
        on_delete=models.CASCADE, 
        related_name="warehouse_items", 
        verbose_name=_("所属仓库"),
        db_index=True
    )
    item = models.ForeignKey(
        Item, 
        on_delete=models.CASCADE, 
        verbose_name=_("物品"),
        db_index=True
    )
    quantity = models.IntegerField(
        default=1, 
        verbose_name=_("物品数量"),
        validators=[models.MinValueValidator(1)]
    )
    slot_index = models.IntegerField(verbose_name=_("格子索引"))

    class Meta:
        verbose_name = _("仓库物品")
        verbose_name_plural = _("仓库物品")
        unique_together = ("warehouse", "slot_index")
        constraints = [
            # 格子索引必须在 0 到 总格子数-1 范围内
            models.CheckConstraint(
                check=models.Q(slot_index__gte=0) & models.Q(slot_index__lt=models.F('warehouse__total_slots')),
                name='warehouse_item_slot_index_limit'
            ),
            # 物品数量不能超过堆叠上限
            models.CheckConstraint(
                check=models.Q(quantity__lte=models.F('item__stack_limit')),
                name='warehouse_item_quantity_limit'
            )
        ]

    def __str__(self):
        return f"仓库格子{self.slot_index} - {self.item.name} x {self.quantity}"

    def clean(self):
        """自定义校验：格子索引和物品数量"""
        # 校验格子索引
        if self.slot_index < 0 or self.slot_index >= self.warehouse.total_slots:
            raise ValidationError(_(f"仓库格子索引必须在 0 到 {self.warehouse.total_slots-1} 之间！"))
        # 校验物品数量
        if self.quantity > self.item.stack_limit:
            raise ValidationError(_(f"物品数量不能超过堆叠上限 {self.item.stack_limit}！"))
        # 校验物品阵营限制
        if self.item.camp_limit != 'all' and self.item.camp_limit != self.warehouse.player.camp:
            raise ValidationError(_("该物品仅限%s玩家使用！") % self.item.get_camp_limit_display())