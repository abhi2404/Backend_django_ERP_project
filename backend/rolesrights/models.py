from email.policy import default
import imp
from django.db import models
from mustroll.models import masterDropdown
from HRMaster.models.models import *
from mustroll.models import *
# Create your models here.


class roles(models.Model):
    label = models.CharField(max_length=200, db_column='role_name')
    hrs = models.IntegerField(null=True, default=None)
    marks = models.IntegerField(null=True, default=None)
    role_type = models.ForeignKey(
        masterDropdown, models.CASCADE, blank=True, null=True,  related_name='role_type')
    is_Edited = models.IntegerField(blank=True, default=1)
    is_Delete = models.IntegerField(blank=True, default=1)
    status = models.CharField(max_length=20, default="INSERT")

    def __str__(self):
        return self.label


class AssignRole(models.Model):
    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT)
    roles_type = models.ForeignKey(
        masterDropdown, db_index=True, on_delete=models.PROTECT)
    roles = models.JSONField()
    is_Edited = models.IntegerField(blank=True, default=1)
    is_Delete = models.IntegerField(blank=True, default=1)
    status = models.CharField(default="INSERT", max_length=20)
    timestamp = models.DateTimeField(default=datetime.now())


class EmployeeLeftPannel(models.Model):
    sno=models.AutoField(primary_key=True)
    parent = models.ForeignKey(
        'self', models.SET_NULL,default=None,related_name='children',null=True)
    link_name=models.CharField(max_length=30,null=True,blank=True)
    link_address=models.SlugField(max_length=50,null=True,default=None)
    icons=models.CharField(max_length=20,null=True)
    role=models.ForeignKey(roles,db_column='role',null=True,on_delete=models.SET_NULL)
    priority=models.IntegerField()
    app_name=models.CharField(null=True,default=null,max_length=20)
    is_visible=models.BooleanField(default=1)

    class Meta:
        db_table='EmployeeLeftPannel'