from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

#import models
from mustroll.models import masterDropdown

#import serializers
from api.mustroll.serializer import MustollMainDropSerializer, MustollDropOperationsSerializer


# mustRoll mainDropdown
class mainDropDown(APIView):

    # Filter data for parent none && status DELETE
    def get_queryset(self, mustr_data):
        return mustr_data.filter(parent=None).exclude(status='DELETE')

    # View For Mustroll main Dropdown
    def get(self, request):
        mustr_dropdown = masterDropdown.objects.all()
        drop_data = self.get_queryset(mustr_dropdown)
        srlz_data = MustollMainDropSerializer(drop_data, many=True)
        return Response(srlz_data.data, status=status.HTTP_200_OK)


# mustroll main dropdown operations i.e get, put, delete, post
class mainDropdownOperations(APIView):

    # Get data filtered by primary key

    def get(self, request, pk):
        try:
            data = masterDropdown.objects.get(id=pk)
        except masterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        srlz = MustollDropOperationsSerializer(data)
        return Response(srlz.data, status=status.HTTP_200_OK)

    # Add child Categories using parent primary key

    def post(self, request, pk):
        max_level = masterDropdown.objects.filter(
            id=request.data['parent']).values('max_level')  # get max_level of parent
        same_data = masterDropdown.objects.filter(
            parent=request.data['parent'], label=request.data['title'])  # get inserted data if exist
        if len(same_data) != 0:
            return Response({'error': 'Label already exist!'}, status=status.HTTP_409_CONFLICT)
        request.data['max_level'] = max_level[0]['max_level']-1
        srlz = MustollDropOperationsSerializer(data=request.data)
        if srlz.is_valid():
            srlz.save()
            return Response(srlz.data, status=status.HTTP_201_CREATED)
        else:
            return Response(srlz.errors, status=status.HTTP_404_NOT_FOUND)

    # update data using primary key

    def put(self, request, pk):
        try:
            drop_data = masterDropdown.objects.get(pk=pk)
        except masterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        check_same_entry = masterDropdown.objects.filter(
            parent=request.data['parent'], label=request.data['title'])
        if len(check_same_entry) != 0:
            return Response({'error': 'Label already exist'}, status=status.HTTP_409_CONFLICT)
        srlz = MustollDropOperationsSerializer(drop_data, request.data)
        if srlz.is_valid():
            srlz.save()
            return Response(srlz.data, status=status.HTTP_201_CREATED)
        else:
            return Response(srlz.errors, status=status.HTTP_400_BAD_REQUEST)

    # delete data using primary key

    def delete(self, request, pk):
        try:
            drop_data = masterDropdown.objects.get(pk=pk)
        except masterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        drop_data.delete()
        return Response({"msg": "Successfully Deleted"}, status=status.HTTP_204_NO_CONTENT)
