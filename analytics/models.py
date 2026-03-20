from django.db import models
from accounts.models import User



class RiskAssessment(models.Model):
    member = models.ForeignKey(User, on_delete=models.PROTECT)
    score = models.IntegerField()
    category = models.CharField(max_length=50)
    evaluated_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.member.username} - Score: {self.score}"