from django.db import models

class AccountEntry(models.Model):
    # 날짜
    date = models.DateField()
    # 수입/지출 구분
    type = models.CharField(max_length=10)
    # 금액
    amount = models.IntegerField()
    # 내용
    description = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.date} - {self.description} ({self.amount})"