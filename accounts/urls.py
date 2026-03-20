# F:\another_crossgate_eden\accounts\urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'  # 命名空间，避免路由冲突

urlpatterns = [
    # ==================== 基础账号功能 ====================
    # 账号模块首页
    path('', views.index, name='index'),

    # 登录（Django自带视图，增强配置）
    path('login/', auth_views.LoginView.as_view(
        template_name='accounts/login.html',  # 自定义登录模板
        redirect_authenticated_user=True,  # 已登录用户访问登录页自动重定向
        next_page='accounts:player_info'  # 登录成功后默认跳转至玩家信息页
    ), name='login'),

    # 退出登录（指定退出后跳转页）
    path('logout/', auth_views.LogoutView.as_view(
        next_page='accounts:login'  # 退出后返回登录页
    ), name='logout'),

    # 注册
    path('register/', views.register, name='register'),

    # ==================== 角色/职业功能 ====================
    # 角色选择
    path('character_select/', views.character_select, name='character_select'),

    # 创建角色
    path('character_create/', views.character_create, name='character_create'),

    # 玩家信息主页
    path('player/info/', views.player_info, name='player_info'),

    # 职业列表
    path('profession/list/', views.profession_list, name='profession_list'),

    # 选择职业（带职业ID参数）
    path('profession/choose/<int:prof_id>/', views.choose_profession, name='choose_profession'),

    # ==================== 背包/仓库/武器库 ====================
    # 背包视图
    path('backpack/', views.backpack_view, name='backpack'),

    # 仓库视图
    path('warehouse/', views.warehouse_view, name='warehouse'),

    # 武器库（科技侧专用）
    path('weapon/library/', views.weapon_library, name='weapon_library'),

    # ==================== API接口 ====================
    # 玩家基础信息API
    path('api/player/basic/', views.api_player_basic, name='api_player_basic'),
    path('password_reset/',views.password_reset,name='password_reset')
]