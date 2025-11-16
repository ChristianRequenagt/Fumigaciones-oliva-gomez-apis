from rest_framework import serializers
#Model
from app.models import ControlMethods

class ControlMethodsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ControlMethods
        fields = ['id', 'control_method_name']