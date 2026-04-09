# F:\another_crossgate_eden\accounts\views.py
from django.http import JsonResponse
from django.contrib.auth import login as auth_login  # 新增：处理登录后逻辑
from django.contrib.auth import authenticate  # 补充缺失的 authenticate
from django.shortcuts import get_object_or_404, redirect, render
from django.db import transaction, IntegrityError
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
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
from .forms import CharacterCreateForm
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
def character_create(request):
    # 1. 处理 GET 请求：渲染角色创建表单
    if request.method == 'GET':
        form = CharacterCreateForm()
        return render(
            request,
            'accounts/character_create.html',  # 你的创建页面模板
            {'form': form}
        )

    # 2. 处理 POST 请求：提交表单创建角色
    elif request.method == 'POST':
        form = CharacterCreateForm(request.POST)

        # 验证表单数据
        if not form.is_valid():
            # 表单验证失败：返回表单页面并显示错误
            return render(
                request,
                'accounts/character_create.html',
                {'form': form}
            )

        try:
            # 使用事务保证原子性：先置旧角色为非活跃，再创建新角色
            with transaction.atomic():
                # 将当前用户的所有活跃角色置为非活跃（解决唯一约束问题）
                Character.objects.filter(
                    user=request.user,
                    is_active=True
                ).update(is_active=False)

                # 创建新角色（自动填充用户、默认值等）
                character = form.save(commit=False)  # 不立即保存到数据库
                character.user = request.user  # 关联当前登录用户
                character.is_active = True  # 标记为活跃角色
                character.level = 1  # 默认等级
                character.exp = 0  # 默认经验
                # 补充其他默认值（根据你的模型字段调整）
                character.hp = 100
                character.max_hp = 100
                character.save()  # 最终保存到数据库

            # 创建成功：提示并跳转
            messages.success(request, f"角色「{character.nickname}」创建成功！")
            return redirect('character_list')  # 跳转到角色列表页（需确保该 URL 已配置）

        except IntegrityError:
            # 捕获数据库约束异常：返回表单并提示
            messages.error(request, "创建失败：你已拥有活跃角色，请先注销旧角色！")
            return render(
                request,
                'accounts/character_create.html',
                {'form': form}
            )

        except Exception as e:
            # 捕获其他未知异常：友好提示 + 日志（可选）
            messages.error(request, f"创建失败：{str(e)}")
            return render(
                request,
                'accounts/character_create.html',
                {'form': form}
            )

    # 兜底：如果请求方法既不是 GET 也不是 POST，返回 405 错误
    return render(
        request,
        '405.html',  # 你可以创建一个 405 错误页面
        status=405
    )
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