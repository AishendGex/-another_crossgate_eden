# F:\another_crossgate_eden\accounts\urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'  # 命名空间，避免路由冲突

urlpatterns = [
    # 登录（Django自带视图）
    path('login/', auth_views.LoginView.as_view(
        template_name='accounts/login.html',
        redirect_authenticated_user=True,
    ), name='login'),

    # 退出登录
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # 注册
    path('register/', views.register, name='register'),

    # 角色选择
    path('character_select/', views.character_select, name='character_select'),

    # 创建角色
    path('character_create/', views.character_create, name='character_create'),
]