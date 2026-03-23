# F:\another_crossgate_eden\accounts\views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth import login as auth_login  # 新增：处理登录后逻辑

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


# ========== 新增/修改 登录相关视图 ==========
def login(request):
    """登录视图（完善版：登录后检查角色）"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        # 验证用户（Django内置认证）
        from django.contrib.auth import authenticate
        user = authenticate(request, username=username, password=password)

        if user is not None:
            auth_login(request, user)  # 完成登录
            # 检查该账号下的角色数量
            player_chars = PlayerUser.objects.filter(user=user)  # 假设PlayerUser关联到Django User，且一个User对应多个角色
            if player_chars.exists():
                # 有角色 → 跳转到角色选择页
                return redirect('accounts:character_select')
            else:
                # 无角色 → 跳转到创建角色页
                return redirect('accounts:character_create')
        else:
            messages.error(request, "用户名或密码错误！")

    # GET请求 → 渲染登录页
    return render(request, "accounts/login.html")

# ========== 完善角色选择/创建逻辑 ==========
@login_required  # 必须登录才能访问
def character_select(request):
    """角色选择视图（卡片展示）"""
    # 获取当前账号下的所有角色（最多5个）
    player_chars = PlayerUser.objects.filter(user=request.user)[:5]
    return render(request, "accounts/character_select.html", {
        "characters": player_chars,
        "max_chars": 5,
        "current_count": player_chars.count()
    })






# ======================================
# 首页 / 玩家中心
# ======================================
@login_required
def character_enter(request, char_id):
    """选择角色并进入游戏"""
    char = get_object_or_404(PlayerUser, id=char_id, user=request.user)
    # 可在这里记录当前选中的角色（比如session）
    request.session['current_char_id'] = char.id
    messages.success(request, f"欢迎 {char.nickname} 进入Crossgate Eden！")
    return redirect('accounts:index')  # 跳转到游戏首页/玩家中心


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
    """创建角色视图（增加逻辑校验）"""
    if request.method == 'POST':
        nickname = request.POST.get('nickname')
        camp = request.POST.get('camp')

        # 1. 检查角色数量（最多5个）
        current_chars = PlayerUser.objects.filter(user=request.user).count()
        if current_chars >= 5:
            messages.error(request, "最多只能创建5个角色！")
            return redirect('accounts:character_select')

        # 2. 检查角色名是否重复（当前账号下）
        if PlayerUser.objects.filter(user=request.user, nickname=nickname).exists():
            messages.error(request, "该角色名已存在！")
            return redirect('accounts:character_create')

        # 3. 创建角色（补充PlayerUser必要字段）
        PlayerUser.objects.create(
            user=request.user,
            nickname=nickname,
            camp=camp,
            level=1,  # 初始等级
            exp=0,  # 初始经验
            hp=100,  # 初始血量
            max_hp=100,
            mp=50,  # 初始蓝量
            max_mp=50,
            ip=0,  # 初始能量（自定义字段）
            max_ip=100,
            current_map_id=1  # 初始地图ID
        )

        messages.success(request, f"角色「{nickname}」创建成功！")
        return redirect('accounts:character_select')

    # GET请求 → 渲染创建页
    return render(request, "accounts/character_create.html")


def password_reset(request):
    """忘记密码"""
    return render(request, "accounts/password_reset.html")