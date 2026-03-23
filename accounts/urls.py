# accounts/urls.py
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # 基础路由
    path('', views.index, name='index'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('password_reset/', views.password_reset, name='password_reset'),

    # 角色相关
    path('character/select/', views.character_select, name='character_select'),
    path('character/create/', views.character_create, name='character_create'),
    path('character/enter/<int:char_id>/', views.character_enter, name='character_enter'),

    # 其他原有路由
    path('player/info/', views.player_info, name='player_info'),
    path('profession/list/', views.profession_list, name='profession_list'),
    path('profession/choose/<int:prof_id>/', views.choose_profession, name='choose_profession'),
    path('backpack/', views.backpack_view, name='backpack_view'),
    path('warehouse/', views.warehouse_view, name='warehouse_view'),
    path('weapon/library/', views.weapon_library, name='weapon_library'),

    # API
    path('api/player/basic/', views.api_player_basic, name='api_player_basic'),
]