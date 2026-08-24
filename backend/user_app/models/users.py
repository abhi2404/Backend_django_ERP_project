from datetime import datetime
from email.policy import default
from tokenize import Triple
from django.db import models
from django.contrib.auth.models import AbstractUser as user


class User(user):
    is_superuser = models.IntegerField(default=0)
    is_staff = models.IntegerField(default=1)
    is_active = models.IntegerField(default=1)
    date_joined = models.DateTimeField(default=datetime.now())
    user_type = models.CharField(max_length=10,default='staff')
    profile_img = models.CharField(null=True, default=None,max_length=25)
    character_certi = models.CharField(null=True, default=None,max_length=25)
    medical_certi = models.CharField(null=True, default=None,max_length=25)
    exp_certi = models.CharField(null=True, default=None,max_length=25)
    fcm = models.CharField(max_length=256, null=True, default=None)

    def __int__(self):
        return self.id
