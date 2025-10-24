from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class LawyerProfile(models.Model):
    user = models.ForeignKey(User, blank=True,null=True, on_delete=models.CASCADE, related_name="Lawyer_users")
    bar_id = models.CharField(max_length=50, unique=True,blank=True,null=True)
    experience_years = models.IntegerField(default=0)