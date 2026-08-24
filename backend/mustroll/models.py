from django.db import models
from MySQLdb import Timestamp
# Create your models here.


class masterDropdown(models.Model):
    label = models.CharField(max_length=200)
    parent = models.ForeignKey(
        'self', models.CASCADE, blank=True, null=True, related_name='children')
    max_level = models.IntegerField(default=0)
    is_Edited = models.IntegerField(blank=True, default=1)
    is_Delete = models.IntegerField(blank=True, default=1)
    status = models.CharField(max_length=20, default="INSERT")

    def __str__(self):
        return self.label
