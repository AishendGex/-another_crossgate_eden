# accounts/forms.py 内容：
from django import forms
from .models import Character

class CharacterCreateForm(forms.ModelForm):
    class Meta:
        model = Character
        fields = ['nickname', 'camp', 'talent_source']  # 只保留用户需要填写的字段
        exclude = ['user', 'is_active', 'level', 'exp']  # 排除自动填充的字段