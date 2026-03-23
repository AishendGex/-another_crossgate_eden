# F:\another_crossgate_eden\accounts\views.py
from django.http import JsonResponse
from django.contrib.auth import login as auth_login  # 新增：处理登录后逻辑
from django.contrib.auth import authenticate  # 补充缺失的 authenticate
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import (
    Character,  # 补充导入 Character（原代码缺失）
    Profession,
    PlayerProfession,
    PlayerWeaponLibrary,
    PlayerBackpack,
    BackpackItem,
    PlayerWarehouse,
    WarehouseItem
)

# ========== 新增/修改 登录相关视图 ==========
# views.py - login 视图
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # 登录成功：清空所有旧消息（关键！）
            from django.contrib import messages
            storage = messages.get_messages(request)
            storage.used = True  # 标记消息已读取，不再显示

            auth_login(request, user)
            has_character = Character.objects.filter(user=user).exists()

            if has_character:
                return redirect('accounts:character_select')
            else:
                return redirect('accounts:character_create')
        else:
            # 仅登录失败时添加错误消息
            messages.error(request, "用户名或密码错误！")
            return render(request, "accounts/login.html")

    return render(request, "accounts/login.html")
# ========== 完善角色选择/创建逻辑 ==========
# 必须登录才能访问
@login_required
def character_select(request):
    """角色选择视图（适配新模型）"""
    # 获取当前用户的所有角色
    characters = Character.objects.filter(user=request.user)
    char_count = characters.count()
    max_chars = 5  # 最大角色数限制

    return render(request, "accounts/character_select.html", {
        "characters": characters,
        "current_count": char_count,
        "max_chars": max_chars
    })





# ======================================
# 首页 / 玩家中心
# ======================================
@login_required
def character_enter(request, char_id):
    """选择角色并进入游戏（修复版）"""
    # 1. 校验角色归属（仅当前用户的角色可选择）
    char = get_object_or_404(Character, id=char_id, user=request.user)

    # 2. 将该角色设为活跃（自动取消其他角色的活跃状态）
    Character.objects.filter(user=request.user, is_active=True).update(is_active=False)
    char.is_active = True
    char.save()

    # 3. 将当前角色ID存入会话（关键！供首页读取）
    request.session['current_char_id'] = char.id

    # 4. 提示并跳转首页（确保跳转地址正确）
    messages.success(request, f"欢迎 {char.nickname} 进入Crossgate Eden！")
    return redirect('accounts:index')  # 确保 'accounts:index' 指向 /accounts/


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


@login_required
# views.py - character_create 视图
@login_required
def character_create(request):
    # 清空登录阶段的残留消息（双重保险）
    storage = messages.get_messages(request)
    storage.used = True

    if request.method == 'POST':
        nickname = request.POST.get('nickname')
        camp = request.POST.get('camp')

        # 校验角色名不能为空
        if not nickname or nickname.strip() == "":
            messages.error(request, "角色名不能为空！")
            return render(request, "accounts/character_create.html")

        # 检查角色名是否重复
        if Character.objects.filter(nickname=nickname).exists():
            messages.error(request, "该角色名已被使用！")
            return render(request, "accounts/character_create.html")

        # 创建角色
        Character.objects.create(
            user=request.user,
            nickname=nickname.strip(),
            camp=camp,
            is_active=True
        )
        messages.success(request, f"角色「{nickname}」创建成功！")
        return redirect('accounts:character_select')

    # GET请求：渲染创建页（无任何旧消息）
    return render(request, "accounts/character_create.html")

def password_reset(request):
    """忘记密码"""
    return render(request, "accounts/password_reset.html")


# views.py
@login_required
def index(request):
    """游戏首页（修复版）"""
    current_char = None
    system_messages = []  # 预留系统消息，可后续扩展

    # 1. 优先从会话读取角色ID（效率更高）
    char_id = request.session.get('current_char_id')
    if char_id:
        try:
            current_char = Character.objects.get(id=char_id, user=request.user, is_active=True)
        except Character.DoesNotExist:
            # 会话ID无效，从数据库读取活跃角色
            current_char = Character.objects.filter(user=request.user, is_active=True).first()
            # 更新会话ID
            if current_char:
                request.session['current_char_id'] = current_char.id
    else:
        # 会话无ID，直接读取数据库活跃角色
        current_char = Character.objects.filter(user=request.user, is_active=True).first()
        if current_char:
            request.session['current_char_id'] = current_char.id

    # 2. 传递变量到模板
    context = {
        'current_char': current_char,
        'system_messages': system_messages  # 预留系统消息字段
    }
    return render(request, 'accounts/index.html', context)