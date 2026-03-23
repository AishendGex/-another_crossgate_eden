# accounts/urls.py 完整修正版
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # 基础路由
    path('', views.index, name='index'),
    path('login/', views.login, name='login'),  # 结尾带/
    path('register/', views.register, name='register'),  # 结尾带/
    path('password_reset/', views.password_reset, name='password_reset'),  # 结尾带/

    # 角色相关（关键：所有路由结尾必须带/）
    path('character/select/', views.character_select, name='character_select'),  # 结尾带/
    path('character/create/', views.character_create, name='character_create'),  # 结尾带/
    path('character/enter/<int:char_id>/', views.character_enter, name='character_enter'),  # 结尾带/

    # 其他原有路由
    path('player/info/', views.player_info, name='player_info'),
    path('profession/list/', views.profession_list, name='profession_list'),
    #    修正：将 name='choose_profession' 的路由指向 views.choose_profession
    path('profession/choose/<int:prof_id>/', views.choose_profession, name='choose_profession'),
    path('backpack/', views.backpack_view, name='backpack_view'),
    path('warehouse/', views.warehouse_view, name='warehouse_view'),
    path('weapon/library/', views.weapon_library, name='weapon_library'),

    # API
    path('api/player/basic/', views.api_player_basic, name='api_player_basic'),
]
