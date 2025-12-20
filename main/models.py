from django.db import models

# 1. 유저(Member) - 아이디 / 비밀번호 / 이름 / 돈
class Member(models.Model):
    userid = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=50)
    name = models.CharField(max_length=50)
    initial_asset = models.IntegerField(default=0) 

    def __str__(self):
        return self.name

# 2. 소분류 (Category)
class Category(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE) # Member와 연결
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

# 3. 가계부 내역 (AccountEntry)
class AccountEntry(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE) # Member와 연결
    type = models.CharField(max_length=10, default='지출')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    amount = models.IntegerField()
    description = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.date} - {self.description}"