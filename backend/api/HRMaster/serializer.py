from asyncore import read
from cProfile import label
from dataclasses import fields
from multiprocessing.sharedctypes import Value
from os import write
from pyexpat import model
from statistics import mode
from rest_framework import serializers
from HRMaster.models.models import *
from user_app.models.users import *

# HR main dropdown serializer


class HRMainDropSerializer(serializers.ModelSerializer):
    value = serializers.IntegerField(source='id', read_only=True,)

    class Meta:
        model = HRMasterDropdown
        exclude = ('id', 'parent')


# HR Dropdown Operations serializer
class HRDropOperationsSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='label')
    key = serializers.CharField(source='id', read_only=True,)

    class Meta:
        model = HRMasterDropdown
        exclude = ('id', 'label',)

    def get_fields(self):
        fields = super(HRDropOperationsSerializer, self).get_fields()
        fields['children'] = HRDropOperationsSerializer(
            many=True, read_only=True,)
        return fields


class EmployeeDropdown(serializers.ModelSerializer):
    value = serializers.CharField(source='user_id', read_only=True,)
    label = serializers.SerializerMethodField()

    def get_label(self, obj):
        return '{} ({})'.format(obj.name, obj.empCode)

    class Meta:
        model = EmployeePrimDetail
        fields = ('label', 'value',)


# Employee details
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        exclude = ('last_login', 'is_superuser',
                   'is_staff', 'is_active', 'date_joined', 'groups', 'user_permissions')

    def create(self, validated_data):
        user = super(UserSerializer, self).create(validated_data)
        user.set_password(validated_data['password'])
        user.save()
        return user


class EmployeePrimDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeePrimDetail
        exclude = ('emp_status',)
        read_only_fields = ('user',)


class EmployeePerDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeePerDetail
        fields = '__all__'
        read_only_fields = ('user',)


class EmployeeAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeAddress
        fields = '__all__'
        read_only_fields = ('user',)


class EmployeeAcademicsSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeAcademics
        exclude = ('id',)
        read_only_fields = ('user',)


class EmployeeExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeExperience
        exclude = ('id', 'timestamp')
        read_only_fields = ('user', 'added_by')


class reportingSerializer(serializers.ModelSerializer):
    class Meta:
        model = reporting
        exclude = ('sno',)
        read_only_fields = ('user',)


class AarReportingSerializer(serializers.ModelSerializer):
    class Meta:
        model = AarReporting
        exclude = ('sno',)
        read_only_fields = ('user',)


class SeperationReportingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeperationReporting
        exclude = ('sno',)
        read_only_fields = ('user',)
