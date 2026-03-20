# another_crossgate_eden/middleware.py（修正版）
from django.shortcuts import redirect
from django.conf import settings

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. 排除不需要登录的URL（必须包含登录/注册页）
        exempt_paths = [
            settings.LOGIN_URL,  # 核心：排除登录页
            '/accounts/register/',  # 排除注册页
            # '/admin/',  # 可选：排除后台
            # '/static/', '/media/',  # 排除静态文件
        ]

        # 2. 检查当前路径是否在豁免列表
        current_path = request.path
        if any(current_path.startswith(path) for path in exempt_paths):
            response = self.get_response(request)
            return response

        # 3. 未登录且不在豁免列表 → 跳转到登录页
        if not request.user.is_authenticated:
            return redirect(f"{settings.LOGIN_URL}?next={current_path}")

        response = self.get_response(request)
        return response