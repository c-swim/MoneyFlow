from django import forms
from .models import AccountEntry, Category, Member

# 1. 회원가입 폼
class SignupForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['userid', 'password', 'name', 'initial_asset']
        
        widgets = {
            'password': forms.PasswordInput()
        }
        
        labels = {
            'userid': '아이디',
            'password': '비밀번호',
            'name': '이름',
            'initial_asset': '현재 가진 돈'
        }

# 2. 로그인 폼
class LoginForm(forms.Form):
    userid = forms.CharField(max_length=50, label="아이디")
    password = forms.CharField(widget=forms.PasswordInput, label="비밀번호")

# 3. 가계부 입력 폼
class AccountEntryForm(forms.ModelForm):
    description = forms.CharField(required=False, label="내용")

    class Meta:
        model = AccountEntry
        fields = ['date', 'category', 'amount', 'description']
        labels = {
            'date': '날짜',
            'category': '소분류',
            'amount': '금액',
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    # 폼 생성 시 내 카테고리만 보이게 하기
    def __init__(self, member_id, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(member_id=member_id)

# 4. 카테고리 입력 폼
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']