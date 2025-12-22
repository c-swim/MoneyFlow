from django.shortcuts import render, redirect
from .models import AccountEntry, Category, Member
from .forms import AccountEntryForm, CategoryForm, LoginForm, SignupForm
from django.db.models import Sum

# 로그인 체크
def get_current_member(request):
    member_id = request.session.get('member_id')
    if member_id:
        return Member.objects.get(id=member_id)
    return None

# 1. 회원가입
def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        
        if form.is_valid():
            member = form.save()
            default_list = ['식비', '교통비', '문화생활', '공과금', '월급', '기타']
            for cat_name in default_list:
                Category.objects.create(member=member, name=cat_name)
            
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'main/signup.html', {'form': form})

# 2. 로그인
def login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            userid = form.cleaned_data['userid']
            password = form.cleaned_data['password']
            
            # DB에서 아이디/비번 일치하는 사람 찾기
            try:
                member = Member.objects.get(userid=userid, password=password)
                request.session['member_id'] = member.id 
                return redirect('index')
            except Member.DoesNotExist:
                error = "아이디 또는 비밀번호가 틀렸습니다."
                return render(request, 'main/login.html', {'form': form, 'error': error})
    else:
        form = LoginForm()
    return render(request, 'main/login.html', {'form': form})

# 3. 로그아웃
def logout(request):
    request.session.clear() # 세션 날리기
    return redirect('login')

# 4. 메인 화면
def index(request):
    member = get_current_member(request)
    if not member: return redirect('login')

    entry_form = AccountEntryForm(member.id)
    category_form = CategoryForm()

    if request.method == 'POST':
        # 1. 소분류 추가 로직
        if 'category_add' in request.POST:
            category_form = CategoryForm(request.POST)
            if category_form.is_valid():
                cat = category_form.save(commit=False)
                cat.member = member
                cat.save()
                return redirect('index')

        # 2. 가계부 내역 등록 로직
        elif 'entry_add' in request.POST:
            entry_form = AccountEntryForm(member.id, request.POST)
            if entry_form.is_valid():
                entry = entry_form.save(commit=False)
                entry.member = member

                calc_type = request.POST.get('is_expense')
                raw_amount = abs(entry.amount)
                if calc_type == 'minus':
                    entry.type = '지출'
                    entry.amount = -raw_amount
                else:
                    entry.type = '수입'
                    entry.amount = raw_amount
                
                entry.save()
                return redirect('index')

    entries = AccountEntry.objects.filter(member=member).order_by('-date')
    
    total_sum = entries.aggregate(Sum('amount'))['amount__sum'] or 0
    balance = member.initial_asset + total_sum

    return render(request, 'main/index.html', {
        'member': member,
        'entries': entries,
        'balance': balance,
        'entry_form': entry_form,
        'category_form': category_form
    })
    
# 5. 내역 추가
def add_entry(request):
    member = get_current_member(request)
    if not member: return redirect('login')

    if request.method == 'POST':
        form = AccountEntryForm(member.id, request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.member = member
            entry.save()
            return redirect('index')
    else:
        form = AccountEntryForm(member.id)
    return render(request, 'main/add_entry.html', {'form': form})

# 6. 소분류 추가
def add_category(request):
    member = get_current_member(request)
    if not member: return redirect('login')

    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.member = member
            cat.save()
            return redirect('add_entry')
    else:
        form = CategoryForm()
    return render(request, 'main/add_category.html', {'form': form})

#7.소분류합산
def category(request):
    member = get_current_member(request)
    if not member:
        return redirect('login')
        
    categories = Category.objects.filter(member=member)
    selected_id = request.GET.get('category_id')
    start_date = request.GET.get('end_date')
    search_keyword = request.GET.get('search', '')
    
    selected_category = None
    total_income = 0
    total_outcome = 0
    total = 0
    entries = []
    
    if selected_id:
        try:
            selected_category = Category.objects.get(id=selected_id, member=member)
            entries = Accountentry.objects.filter(category=selected_category, member=member)
        if start_date:
            entries = entries.filter(date__gte=start_date)
        if end_date:
            entries = entries.filter(date--lte=end_date)
        if search_keyword:
            entries = entries.filter(description__icontains=search_keyword)
        entries = entries.order_by('-date')
        total_income = entries.filter(amount__gt=0).aggregate(Sum('amount'))['amount__sum'] or 0
        total_outcome = abs(entries.filter(amount__lt=0).aggregate(Sum('amount'))['amount__sum'] or 0)
        total = total_income - total_outcome
    except Category.DoesNotExist:
    pass

#DATA
context = {
    'member': member,
    'catergories': categories,
    'selected_category': selected_category,
    'total_income': total_income,
    'total_outcome': total_outcome,
    'total': total,
    'entries': entries,
    'start_date': start_date or '',
    'end_date': end_date or '',
    'search_keyword': search_keyword,
}
return render(request, 'main/category_sum.html', context)
