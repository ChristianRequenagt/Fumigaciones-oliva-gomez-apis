from rest_framework import serializers
#Model
from app.models import PlagueType

class PlagueTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlagueType
        fields = ['id', 'plague_type_name']
        read_only_fields = ['plague_type_name']