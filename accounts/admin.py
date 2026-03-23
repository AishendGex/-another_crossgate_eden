# admin.py
from django.contrib import admin
from .models import (
    Character,
    Profession,
    PlayerProfession,
    PlayerBackpack,
    BackpackItem,
    PlayerWarehouse,
    WarehouseItem,
    PlayerWeaponLibrary
)

# 自定义Character管理界面
@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    """角色模型管理界面"""
    # 列表显示字段
    list_display = ['nickname', 'user', 'camp', 'level', 'is_active', 'created_at']
    # 搜索字段
    search_fields = ['nickname', 'user__username']
    # 筛选条件
    list_filter = ['camp', 'talent_source', 'level', 'is_active']
    # 只读字段
    readonly_fields = ['created_at', 'updated_at']
    # 编辑表单字段分组
    fieldsets = (
        ('基础信息', {
            'fields': ('user', 'nickname', 'camp', 'talent_source', 'is_active')
        }),
        ('角色属性', {
            'fields': ('level', 'exp', 'hp', 'max_hp', 'ip', 'max_ip', 'mp', 'max_mp')
        }),
        ('位置信息', {
            'fields': ('current_map_id',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # 折叠显示
        }),
    )

# 注册职业模型
@admin.register(Profession)
class ProfessionAdmin(admin.ModelAdmin):
    list_display = ['name', 'pro_type', 'transfer_level', 'second_transfer_level']
    search_fields = ['name', 'desc']
    list_filter = ['pro_type']

# 注册角色-职业绑定模型
@admin.register(PlayerProfession)
class PlayerProfessionAdmin(admin.ModelAdmin):
    list_display = ['character', 'profession', 'created_at']
    search_fields = ['character__nickname', 'profession__name']
    list_filter = ['profession__pro_type']

# 注册背包相关模型
@admin.register(PlayerBackpack)
class PlayerBackpackAdmin(admin.ModelAdmin):
    list_display = ['character', 'slot_count', 'created_at']
    search_fields = ['character__nickname']

@admin.register(BackpackItem)
class BackpackItemAdmin(admin.ModelAdmin):
    list_display = ['backpack', 'item_name', 'count', 'slot_index']
    search_fields = ['item_name', 'item_id']
    list_filter = ['slot_index']

# 注册仓库相关模型
@admin.register(PlayerWarehouse)
class PlayerWarehouseAdmin(admin.ModelAdmin):
    list_display = ['character', 'slot_count', 'created_at']
    search_fields = ['character__nickname']

@admin.register(WarehouseItem)
class WarehouseItemAdmin(admin.ModelAdmin):
    list_display = ['warehouse', 'item_name', 'count', 'slot_index']
    search_fields = ['item_name', 'item_id']
    list_filter = ['slot_index']

# 注册武器库模型
@admin.register(PlayerWeaponLibrary)
class PlayerWeaponLibraryAdmin(admin.ModelAdmin):
    list_display = ['character', 'weapon_count', 'created_at']
    search_fields = ['character__nickname']