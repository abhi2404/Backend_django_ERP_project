from dataclasses import field, fields
from pyexpat import model
from rest_framework import serializers
from rolesrights.models import *


class addRolesSerializer(serializers.ModelSerializer):
    key = serializers.CharField(source='id', read_only=True)
    value = serializers.CharField(source='id', read_only=True)

    class Meta:
        model = roles
        exclude = ('id', 'is_Edited', 'is_Delete', 'status')


class assignRolesSerilizer(serializers.ModelSerializer):
    
    class Meta:
        model = AssignRole
        exclude = ('is_Edited', 'is_Delete', 'status','timestamp','id')
