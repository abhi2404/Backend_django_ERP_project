from rest_framework import serializers
from mustroll.models import masterDropdown
from HRMaster.models import HRMasterDropdown


# serializer for Dropdowns in Mustroll
class MustollDropdownSerializer(serializers.ModelSerializer):
    value = serializers.CharField(source='id', read_only=True,)
    
    class Meta:
        model = masterDropdown
        exclude = ('parent', 'is_Edited',
                   'is_Delete', 'status', 'max_level')

    def get_fields(self):
        fields = super(MustollDropdownSerializer, self).get_fields()
        fields['children'] = MustollDropdownSerializer(
            many=True, read_only=True,)
        return fields

# serializer for Dropdowns in Hr Master Configuration
class HRDropdownSerializer(serializers.ModelSerializer):
    value = serializers.CharField(source='id', read_only=True,)

    class Meta:
        model = HRMasterDropdown
        exclude = ('id', 'parent', 'is_Edited',
                   'is_Delete', 'status', 'max_level')

    def get_fields(self):
        fields = super(HRDropdownSerializer, self).get_fields()
        fields['children'] = HRDropdownSerializer(
            many=True, read_only=True,)
        return fields
