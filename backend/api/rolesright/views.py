from cProfile import label
import stat
from attr import validate
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from itertools import groupby
from django.db.models import F 


from .serializer import *
from rolesrights.models import *


class rolesRightView(APIView):
    def get(self, request):
        data = roles.objects.exclude(status='DELETE').all()
        srlz_data = addRolesSerializer(data, many=True)
        return Response(srlz_data.data, status=status.HTTP_200_OK)

    def post(self, request):
        is_exist = roles.objects.filter(
            label=request.data['label'], role_type=request.data['role_type']).exclude(status='DELETE').exists()  # Check is role already exist
        if(is_exist):
            return Response({'msg': "Role Already Exist!"}, status=status.HTTP_409_CONFLICT)
        data = addRolesSerializer(data=request.data)
        if data.is_valid():
            data.save()
            return Response(data.data, status=status.HTTP_201_CREATED)
        else:
            return Response(data.errors, status=status.HTTP_406_NOT_ACCEPTABLE)


class rolesRightOperationView(APIView):
    def get(self, request, pk):
        try:
            data = roles.objects.filter(role_type=pk).exclude(status='DELETE')
        except:
            return Response({'msg': "No exist"}, status=status.HTTP_400_BAD_REQUEST)
        srlz_data = addRolesSerializer(data, many=True)
        return Response(srlz_data.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        try:
            data = roles.objects.exclude(status='DELETE').get(pk=pk)
        except:
            return Response({'msg': "Not exist"}, status=status.HTTP_400_BAD_REQUEST)
        is_exist = roles.objects.filter(
            label=request.data['label'], role_type=request.data['role_type']).exclude(status='DELETE').exists()  # Checkis role already exist
        if(is_exist):
            return Response({'msg': "Role Already Exist!"}, status=status.HTTP_409_CONFLICT)
        srlz_data = addRolesSerializer(data, request.data)
        if srlz_data.is_valid():
            srlz_data.save()
            return Response(srlz_data.data, status=status.HTTP_202_ACCEPTED)
        else:
            return Response(srlz_data.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        roles.objects.filter(pk=pk).update(status='DELETE')
        return Response({'msg': "Succesfully Deleted!"}, status=status.HTTP_200_OK)


# Assign Roles

class assignRolesView(APIView):
    def get(self, request):
        data=[]
        roles_data = AssignRole.objects.values('user','user__name','user__dept__label','roles','roles_type','roles_type__label').order_by('user')
        for key, group in groupby(roles_data,lambda x:x['user']):
            res={}
            each_role=list(group)
            res['user']=each_role[0]['user']
            res['name']=each_role[0]['user__name']
            res['dept_name']=each_role[0]['user__dept__label']
            rol=[]
            for us in each_role:
                to_append={}
                to_append['roles_type']=us['roles_type']
                to_append['role_name']=us['roles_type__label']
                to_append['roles']=us['roles']
                to_append['roles_data']=list(roles.objects.filter(pk__in=us['roles']).values_list('label',flat=True))
                rol.append(to_append)
            res['data']=rol
            data.append(res)
        return Response(data, status=status.HTTP_200_OK)

    def post(self,request):
        data=request.data   
        res=self.validate_roles(data)
        if len(res)>0:
            roles_srlz=assignRolesSerilizer(data=res,many=True)
            if roles_srlz.is_valid():
                roles_srlz.save()
            else:
                return Response(roles_srlz.errors,status=status.HTTP_400_BAD_REQUEST)

        return Response({'msg':'ok'}, status=status.HTTP_200_OK)
    
    def validate_roles(self,dataa):
        roles_srlz=assignRolesSerilizer(data=dataa,many=True)
        if  not roles_srlz.is_valid():
            return Response(roles_srlz.errors,status=status.HTTP_400_BAD_REQUEST)
        res=[]
        for i in range(len(dataa)):
            emp=AssignRole.objects.filter(roles_type=dataa[i]['roles_type'],user=dataa[i]['user'])
            existing=[]
            if(emp):
                emp=emp.get()
                existing=emp.roles
                existing+=dataa[i]['roles']
                emp.roles=[*set(existing)]
                emp.save()
            else:
                res.append(dataa[i])
        return res

    def put(self,request):
        roles=request.data
        roles_srlz=assignRolesSerilizer(data=roles)
        if not roles_srlz.is_valid():
            return Response(roles_srlz.errors,status=status.HTTP_400_BAD_REQUEST)
        emp=AssignRole.objects.filter(roles_type=roles['roles_type'],user=roles['user'])
        if(emp):
            emp=emp.get()
            emp.roles=roles['roles']
            emp.status="UPDATE"
            emp.save()
            return Response({'msg':'ok'}, status=status.HTTP_200_OK)
        else:
            return Response({'msg':'No content'},status=status.HTTP_204_NO_CONTENT)

class assignRolesOperationsView(APIView):
    def get(self, request, pk):
        try:
            roles_data = AssignRole.objects.exclude(status='DELETE').get(pk=pk)
        except:
            return Response({'msg': "Not exist"}, status=status.HTTP_400_BAD_REQUEST)
        roles_srlz = assignRolesSerilizer(roles_data)
        return Response(roles_srlz.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        try:
            data = AssignRole.objects.exclude(status='DELETE').get(pk=pk)
        except:
            return Response({'msg': "Not exist"}, status=status.HTTP_400_BAD_REQUEST)
        is_exist = AssignRole.objects.filter(
            user=request.data['user'], roles=request.data['roles']).exclude(status='DELETE').exists()
        if(is_exist):
            return Response({'msg': 'This Role is Already Assigned to This employee'}, status=status.HTTP_409_CONFLICT)
        srlz_data = assignRolesSerilizer(data, request.data)
        if srlz_data.is_valid():
            srlz_data.save()
            return Response(srlz_data.data, status=status.HTTP_202_ACCEPTED)
        else:
            return Response(srlz_data.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            AssignRole.objects.filter(pk=pk).update(status='DELETE')
            return Response({'msg': "Succesfully Deleted!"}, status=status.HTTP_200_OK)
        except:
            return Response({'msg': "Not exist"}, status=status.HTTP_400_BAD_REQUEST)
