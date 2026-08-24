from datetime import datetime
from operator import mod
from unittest.util import _MAX_LENGTH
from django.db import models
from django.core.validators import RegexValidator, validate_email
from sqlalchemy import null
from mustroll.models import *
from user_app.models.users import User
# Create your models here.


class AccountsSession(models.Model):
    session = models.CharField(max_length=50, null=True, blank=True)
    Sdate = models.DateField(null=True, blank=True)
    Fdate = models.DateField(null=True, blank=True)
    current_sal_month = models.IntegerField(null=True, blank=True)
    Insertby = models.ForeignKey(
        User, null=True, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, default="INSERT")

    def __str__(self):
        return self.session


class HRMasterDropdown(models.Model):
    label = models.CharField(max_length=200)
    parent = models.ForeignKey(
        'self', models.CASCADE, blank=True, null=True, related_name='children')
    max_level = models.IntegerField(default=0)
    is_Edited = models.IntegerField(blank=True, default=1)
    is_Delete = models.IntegerField(blank=True, default=1)
    status = models.CharField(max_length=20, default="INSERT")

    def __str__(self):
        return self.label


###############Add employee details##############


class EmployeePrimDetail(models.Model):
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$', message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed.")

    user = models.ForeignKey(User, db_index=True, primary_key=True,
                             on_delete=models.PROTECT, related_name='user')
    title = models.ForeignKey(
        masterDropdown, default=None, on_delete=models.DO_NOTHING, null=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    DateOfJoin = models.DateField(null=True)
    mob = models.CharField(max_length=17, blank=True, validators=[
                           phone_regex], default=None)
    alt_mob = models.CharField(max_length=17, blank=True, validators=[
                               phone_regex], default=None,null=True)
    email = models.EmailField(max_length=254, blank=True, default=None, validators=[
                              validate_email], unique=True)
    empCode = models.CharField(
        max_length=25, null=True, db_index=True, default=None)
    cadre = models.ForeignKey(HRMasterDropdown, default=None,
                              on_delete=models.DO_NOTHING, null=True, related_name='cadre')
    ladder = models.ForeignKey(HRMasterDropdown, default=None,
                               on_delete=models.DO_NOTHING, null=True, related_name='ladder')
    current_desg = models.ForeignKey(
        HRMasterDropdown, default=None, on_delete=models.DO_NOTHING, null=True, related_name='current_desgn')
    join_desgn = models.ForeignKey(HRMasterDropdown, default=None,
                                   on_delete=models.DO_NOTHING, null=True, related_name='join_desgn')
    emp_category = models.ForeignKey(
        HRMasterDropdown, default=None, on_delete=models.DO_NOTHING, null=True, related_name='emp_category')
    emp_type = models.ForeignKey(HRMasterDropdown, default=None,
                                 on_delete=models.DO_NOTHING, null=True, related_name='emp_type')
    dept = models.ForeignKey(masterDropdown, default=None,
                             on_delete=models.DO_NOTHING, null=True, related_name='emp_dept')
    child_org = models.ForeignKey(
        masterDropdown, default=None, on_delete=models.DO_NOTHING, null=True, related_name='prim_child_org')
    shift = models.ForeignKey(HRMasterDropdown, default=None,
                              on_delete=models.DO_NOTHING, null=True, related_name='shift')
    emp_status = models.CharField(default="ACTIVE", max_length=20)

    def __str__(self):
        return self.name


class EmployeePerDetail(models.Model):

    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_per', primary_key=True)
    Fname = models.CharField(max_length=255, default=None, null=True)
    Mname = models.CharField(max_length=255, default=None, null=True)
    dob = models.DateField(null=True, blank=True)
    bloodGroup = models.ForeignKey(
        masterDropdown, default=None, null=True, on_delete=models.DO_NOTHING, related_name='bloodgroup')
    gender = models.ForeignKey(masterDropdown, default=None, null=True,
                               on_delete=models.DO_NOTHING, related_name='gender')
    nationality = models.ForeignKey(
        masterDropdown, default=None, null=True, on_delete=models.DO_NOTHING, related_name='nationalit')
    caste = models.ForeignKey(masterDropdown, default=None, null=True,
                              on_delete=models.DO_NOTHING, related_name='caste')
    maratial_status = models.ForeignKey(
        masterDropdown, default=None, null=True, on_delete=models.DO_NOTHING, related_name='maratial_status')
    religion = models.ForeignKey(masterDropdown, default=None, null=True,
                                 on_delete=models.DO_NOTHING, related_name='religion')
    aadhar_number = models.CharField(max_length=20, default=None, null=True)
    pan_no = models.CharField(max_length=20, default=None, null=True)
    bank_Acc_no = models.CharField(max_length=40, default=None, null=True)
    profile_url = models.URLField(null=True, default=None)

    def __str__(self):
        return self.user


class EmployeeAddress(models.Model):

    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_add', primary_key=True)
    p_area = models.CharField(max_length=400, null=True, default=None)
    p_city = models.CharField(max_length=50, null=True,
                              blank=True, default=None)
    p_district = models.CharField(max_length=30, null=True, default=None)
    p_state = models.CharField(max_length=30, null=True, default=True)
    p_pincode = models.CharField(max_length=30, null=True, default=True)
    c_area = models.CharField(max_length=400, null=True, default=None)
    c_city = models.CharField(max_length=50, null=True,
                              blank=True, default=None)
    c_district = models.CharField(max_length=30, null=True, default=None)
    c_state = models.CharField(max_length=30, null=True, default=None)
    c_pincode = models.CharField(max_length=30, null=True, default=None)
    sameAsp=models.BooleanField(default=0,null=True)

    def __str__(self):
        return self.user


class EmployeeAcademics(models.Model):
    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_acad')
    pass_year = models.CharField(max_length=7, default=None, null=True)
    marks_type=models.CharField(max_length=20,default=None,null=True)
    cgpa_or_percent = models.FloatField(max_length=5, null=True, default=True)
    board = models.CharField(max_length=100, default=None, null=True)
    area_spl = models.CharField( default=None,null=True,max_length=50)
    univ_name = models.ForeignKey(HRMasterDropdown, default=None,
                                  on_delete=models.DO_NOTHING, null=True, related_name='univ_name')
    mode_of_degree = models.ForeignKey(
        HRMasterDropdown, default=None, on_delete=models.DO_NOTHING, null=True, related_name='mod')
    degree_status = models.ForeignKey(
        HRMasterDropdown, default=None, on_delete=models.DO_NOTHING, null=True, related_name='deg_status')
    marksheet = models.CharField(max_length=50, null=True, default=None)

    def __str__(self):
        return self.user.name


class EmployeeExperience(models.Model):
    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_exp')
    fdate = models.DateField(null=True, blank=True, default=None)
    Tdate = models.DateField(null=True, blank=True, default=None)
    actual_years = models.IntegerField(blank=True, null=True)
    actual_months = models.IntegerField(blank=True, null=True)
    eff_years = models.IntegerField(blank=True, null=True)
    exp_type=models.CharField(max_length=24,null=True,default=None)
    eff_months = models.IntegerField(blank=True, null=True)
    org = models.CharField(max_length=25, null=True, default=None)
    desgn = models.CharField(max_length=30, null=True, default=None)
    agp = models.IntegerField(null=True, blank=True, db_index=True)
    gross_sal = models.IntegerField(null=True, blank=True)
    remark = models.CharField(max_length=500, null=True, default=None)
    status = models.CharField(max_length=10, default="INSERT")
    added_by = models.ForeignKey(
        EmployeePrimDetail, db_index=True, on_delete=models.PROTECT, related_name='user_added_by')
    timestamp = models.DateTimeField(default=datetime.now())

    def __str__(self):
        return self.user.name


class reporting(models.Model):
    sno = models.AutoField(db_column='Sno', primary_key=True)
    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_rep')
    reporting_to = models.ForeignKey(
        EmployeePrimDetail, db_index=True, on_delete=models.PROTECT, related_name='user_to')
    dept = models.ForeignKey(masterDropdown, db_index=True,
                             on_delete=models.DO_NOTHING, related_name='rep_dept')
    cat_emp = models.ForeignKey(
        HRMasterDropdown, db_index=True, on_delete=models.DO_NOTHING)
    rep_no = models.IntegerField(db_index=True)
    child_org = models.ForeignKey(
        masterDropdown, on_delete=models.DO_NOTHING, db_index=True, related_name='rep_org')

    def __str__(self):
        return self.user.name


class AarReporting(models.Model):
    sno = models.AutoField(db_column='Sno', primary_key=True)
    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_rep_aar')
    reporting_to = models.ForeignKey(
        EmployeePrimDetail, db_index=True, on_delete=models.PROTECT, related_name='user_to_aar')
    dept = models.ForeignKey(masterDropdown, db_index=True,
                             on_delete=models.DO_NOTHING, related_name='aar_dept')
    cat_emp = models.ForeignKey(
        HRMasterDropdown, db_index=True, on_delete=models.DO_NOTHING)
    rep_no = models.IntegerField(db_index=True)
    child_org = models.ForeignKey(
        masterDropdown, on_delete=models.DO_NOTHING, db_index=True, related_name='aar_org')

    def __str__(self):
        return self.user.name

    class Meta:
        db_table = 'HRMaster_AarReporting'


class SeperationReporting(models.Model):
    sno = models.AutoField(db_column='Sno', primary_key=True)
    user = models.ForeignKey(EmployeePrimDetail, db_index=True,
                             on_delete=models.PROTECT, related_name='user_sep')
    reporting_to = models.ForeignKey(
        EmployeePrimDetail, db_index=True, on_delete=models.PROTECT, related_name='user_to_sep')
    dept = models.ForeignKey(masterDropdown, db_index=True,
                             on_delete=models.DO_NOTHING, related_name='sep_dept')
    cat_emp = models.ForeignKey(
        HRMasterDropdown, db_index=True, on_delete=models.DO_NOTHING)
    rep_no = models.IntegerField(db_index=True)
    child_org = models.ForeignKey(
        masterDropdown, on_delete=models.DO_NOTHING, db_index=True, related_name='sep_org')

    def __str__(self):
        return self.user.name

    class Meta:
        db_table = 'HRMaster_SepReporting'
