from rest_framework import serializers

#import Models
from mustroll.models import masterDropdown


# MustROll main dropdown serializer
class MustollMainDropSerializer(serializers.ModelSerializer):
    value = serializers.IntegerField(source='id', read_only=True,)

    class Meta:
        model = masterDropdown
        exclude = ('id', 'parent')


# MustRoll Dropdown Operations serializer
class MustollDropOperationsSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='label')
    key = serializers.CharField(source='id', read_only=True,)

    class Meta:
        model = masterDropdown
        exclude = ('id', 'label', )

    def get_fields(self):
        fields = super(MustollDropOperationsSerializer, self).get_fields()
        fields['children'] = MustollDropOperationsSerializer(
            many=True, read_only=True,)
        return fields
