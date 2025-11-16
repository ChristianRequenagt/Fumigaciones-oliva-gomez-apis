from rest_framework import serializers
#Model
from app.models import Roles

class RolesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Roles
        fields = ['id', 'rol_name', 'insert_date']
        read_only_fields =['insert_date']
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['insert_date'] = instance.insert_date.strftime('%Y-%m-%d') if instance.insert_date is not None else 'NA'
        return data