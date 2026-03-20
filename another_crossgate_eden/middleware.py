# F:\another_crossgate_eden\accounts\middleware.py
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.conf import settings


class LoginRequiredMiddleware:
    """
    全局登录校验中间件
    1. 白名单内的URL无需登录
    2. 其他URL必须登录，否则重定向到登录页
    """

    def __init__(self, get_response):
        self.get_response = get_response
        # 登录白名单（无需登录即可访问的URL）
        self.login_exempt_urls = {
            # reverse('login'),  # Django默认登录页
            reverse('admin:login'),  # 管理员登录页
            reverse('accounts:index'),  # 账号模块首页
            '/',  # 网站根路径
            '/static/',  # 静态文件
            '/media/',  # 媒体文件
        }

    def __call__(self, request):
        # 跳过管理员站点
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        # 检查是否需要登录
        if not request.user.is_authenticated:
            # 检查是否在白名单内
            if not any(request.path.startswith(url) for url in self.login_exempt_urls):
                # 重定向到登录页，并记录原请求路径
                return HttpResponseRedirect(
                    f"{reverse('login')}?next={request.path}"
                )

        response = self.get_response(request)
        return response