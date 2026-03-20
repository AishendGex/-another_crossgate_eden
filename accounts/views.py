# F:\another_crossgate_eden\accounts\views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages


from .models import (
    PlayerUser,
    Profession,
    PlayerProfession,
    PlayerWeaponLibrary,
    PlayerBackpack,
    BackpackItem,
    PlayerWarehouse,
    WarehouseItem
)

# ======================================
# 首页 / 玩家中心
# ======================================
def index(request):
    """账号模块首页"""
    return render(request, "accounts/index.html")


# ======================================
# 玩家信息（必须登录）
# ======================================

def player_info(request):
    """获取当前登录玩家信息页面"""
    player = request.user
    try:
        player_prof = PlayerProfession.objects.get(player=player)
    except PlayerProfession.DoesNotExist:
        player_prof = None

    return render(request, "accounts/player_info.html", {
        "player": player,
        "profession": player_prof
    })


# ======================================
# 职业选择 / 展示
# ======================================

def profession_list(request):
    """职业列表"""
    tech_profs = Profession.objects.filter(pro_type="tech")
    mystic_profs = Profession.objects.filter(pro_type="mystic")

    return render(request, "accounts/profession_list.html", {
        "tech_profs": tech_profs,
        "mystic_profs": mystic_profs
    })



def choose_profession(request, prof_id):
    """选择职业（一个玩家只能选一个）"""
    player = request.user
    prof = get_object_or_404(Profession, id=prof_id)

    # 检查是否已有职业
    if PlayerProfession.objects.filter(player=player).exists():
        messages.error(request, "你已经拥有职业，无法再次选择！")
        return redirect("accounts:profession_list")

    # 阵营必须匹配
    if player.camp != prof.pro_type:
        messages.error(request, "你的阵营无法选择该职业！")
        return redirect("accounts:profession_list")

    # 创建职业绑定
    PlayerProfession.objects.create(
        player=player,
        profession=prof
    )
    messages.success(request, f"成功转职为：{prof.get_name_display()}")
    return redirect("accounts:player_info")


# ======================================
# 背包视图
# ======================================

def backpack_view(request):
    """玩家背包"""
    player = request.user
    backpack, _ = PlayerBackpack.objects.get_or_create(player=player)
    items = BackpackItem.objects.filter(backpack=backpack).order_by("slot_index")

    return render(request, "accounts/backpack.html", {
        "backpack": backpack,
        "items": items
    })


# ======================================
# 仓库视图
# ======================================

def warehouse_view(request):
    """玩家仓库"""
    player = request.user
    warehouse, _ = PlayerWarehouse.objects.get_or_create(player=player)
    items = WarehouseItem.objects.filter(warehouse=warehouse).order_by("slot_index")

    return render(request, "accounts/warehouse.html", {
        "warehouse": warehouse,
        "items": items
    })


# ======================================
# 武器库（科技侧专用）
# ======================================

def weapon_library(request):
    """步兵武器库"""
    player = request.user
    if player.camp != "tech":
        messages.error(request, "只有科技侧玩家可使用武器库")
        return redirect("accounts:player_info")

    weapons = PlayerWeaponLibrary.objects.filter(player=player)
    return render(request, "accounts/weapon_library.html", {
        "weapons": weapons
    })


# ======================================
# 简易 JSON 接口
# ======================================

def api_player_basic(request):
    """返回玩家基础信息 JSON"""
    p = request.user
    return JsonResponse({
        "id": p.id,
        "username": p.username,
        "level": p.level,
        "exp": p.exp,
        "camp": p.camp,
        "hp": p.hp,
        "max_hp": p.max_hp,
        "mp": p.mp,
        "max_mp": p.max_mp,
        "ip": p.ip,
        "max_ip": p.max_ip,
        "current_map_id": p.current_map_id
    })

def register(request):
    """玩家注册视图（基础实现）"""
    return render(request, "accounts/register.html")

def character_select(request):
    """角色选择视图"""
    return render(request, "accounts/character_select.html")

def character_create(request):
    """创建角色视图"""
    return render(request, "accounts/character_create.html")

def password_reset(request):
    """忘记密码"""
    return render(request, "accounts/password_reset.html")