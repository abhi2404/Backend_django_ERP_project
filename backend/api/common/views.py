from importlib.resources import contents
import os
import requests
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status, generics
from backend import settings
from django.views.decorators.csrf import csrf_exempt
from random import randint
from django.http import HttpResponse, JsonResponse
from django.core.files import File

from rolesrights.models import roles

# import Models
from mustroll.models import masterDropdown
from HRMaster.models.models import HRMasterDropdown, EmployeePrimDetail

# import Serializer
from .serializer import MustollDropdownSerializer
from .serializer import HRDropdownSerializer
from ..HRMaster.serializer import *

# View for Mutroll Dropdowns


class MustrollDropDown(APIView):
    def get(self, request, label):
        try:
            data = masterDropdown.objects.filter(
                status='INSERT').get(label=label)
        except masterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        srlz_data = MustollDropdownSerializer(data)
        return Response(srlz_data.data, status=status.HTTP_200_OK)

# View for HR Master Dropdowns


class HRDropDown(APIView):
    def get(self, request, label):
        try:
            data = HRMasterDropdown.objects.filter(
                status='INSERT').get(label=label)
        except HRMasterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        srlz_data = HRDropdownSerializer(data)
        return Response(srlz_data.data, status=status.HTTP_200_OK)


@csrf_exempt
def upload_image(request):
    try:
        folder = request.POST['param']
        if request.FILES['file']:
            file_type = ['csv', 'png', 'jpeg', 'jpg',
                         'pdf', 'gif', 'xls', 'xlsx', 'odf']
            if request.FILES['file'].name.split('.')[-1] not in file_type:
                return JsonResponse({'error': 'This Type Of File Is Not Accepted'}, status=status.HTTP_409_CONFLICT)
            else:
                result = handle_uploaded_file(request.FILES['file'], folder)
                data = request.build_absolute_uri()+result

    except:
        return JsonResponse({'error': 'File Not Uploaded'}, status=status.HTTP_204_NO_CONTENT)

    return JsonResponse({'msg': "File Uploaded", 'data': result, 'path': data}, status=status.HTTP_200_OK)


def handle_uploaded_file(f, folder):
    file_name = f.name
    ext = file_name.split('.')[-1]
    random = randint(10000000, 99999999)
    file_init = folder
    file_init = file_init.split('/')
    file_init = file_init[::-1]
    file_init = file_init[0]
    filename = "%s_%s.%s" % (file_init, random, ext)

    filepath = os.path.join(settings.FILE_PATH, folder, filename)
    directoty = os.path.join(settings.FILE_PATH, folder)

    if not os.path.exists(directoty):
        os.makedirs(directoty)
    with open(filepath, 'wb+') as destination:
        for chunk in f.chunks():
            destination.write(chunk)
    return filename


class pinCode(APIView):
    def get(self, request, pin):
        r = requests.get(
            "https://api.postalpincode.in/pincode/"+pin, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data[0]['Status'] == 'Success':
                return Response(data[0]['PostOffice'][0], status=status.HTTP_200_OK)
            else:
                return Response({'msg': 'No data found'}, status=status.HTTP_204_NO_CONTENT)
        else:
            return Response({'msg': 'Not reachable'}, status=status.HTTP_404_NOT_FOUND)


class employeeCodeUniqueCheck(APIView):
    def get(self, request, emp_code):
        data = EmployeePrimDetail.objects.filter(empCode=emp_code).exists()
        print("aaa = ", data)
        # if data == True:
        # return Response(data, status=status.HTTP_200_OK)
        return Response({'msg': data}, status=status.HTTP_200_OK)


class viewFile(APIView):

    def get(self, request, img):
        try:
            content_tp = 'application/'
            if img.split('.')[-1] != 'pdf':
                content_tp = 'image/'
            with open(settings.FILE_PATH+img.split('_')[0]+'/'+img, 'rb') as pdf:
                response = HttpResponse(
                    pdf, content_type=content_tp+img.split('.')[-1], status=status.HTTP_200_OK)
            return response
        except:
            return Response({'error': 'No image found'}, status=status.HTTP_204_NO_CONTENT)


# Eployee dropdown for multiselect department and category of employee
class MultiEmployeeDropdownView(APIView):

    def get(self, request):
        _dept = self.request.GET.get('dept', None).split(',')
        _desg = self.request.GET.get('desg', None).split(',')
        drop_data = EmployeePrimDetail.objects.filter(
            dept__in=_dept, current_desg__in=_desg)
        srlz = EmployeeDropdown(drop_data, many=True)
        return Response(srlz.data, status=status.HTTP_200_OK)
