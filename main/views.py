from django.shortcuts import render, redirect
from . import models
from . import forms

def index(request):
    # 1. 데이터 저장 로직 (POST)
    if request.method == 'POST':
        form = forms.AccountEntryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('index')

    # 2. 데이터 조회 및 출력 로직 (GET)
    # DB에서 모든 데이터를 가져옴
    entries = models.AccountEntry.objects.all()
    form = forms.AccountEntryForm()

    return render(request, 'main/index.html', {
        'entries': entries,
        'form': form
    })