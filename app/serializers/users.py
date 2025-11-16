from django.utils import timezone
from rest_framework import serializers
from app.models import Users
from .roles import RolesSerializer

class GETUsersSerializer(serializers.ModelSerializer):
    rol = RolesSerializer(many=False, read_only=True)
    class Meta:
        model = Users
        fields = [
            'id', 'first_name', 'last_name', 'username', 'email',
            'password', 'insert_date', 'update_date', 'rol', 'is_active'
        ]
        read_only_fields = ['insert_date']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['rol'] = RolesSerializer(instance.rol).data
        data['insert_date'] = instance.insert_date.strftime('%Y-%m-%d') if instance.insert_date else 'NA'
        data['update_date'] = instance.update_date.strftime('%Y-%m-%d') if instance.update_date else instance.update_date
        return data

class POSTUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = [
            'id', 'first_name', 'last_name', 'username', 'email',
            'password', 'insert_date', 'update_date', 'rol', 'is_active'
        ]
        read_only_fields = ['insert_date']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    def create(self, validated_data):
        user = Users(
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            username=validated_data['username'],
            email=validated_data['email'],
            rol=validated_data['rol'],
            is_active=validated_data.get('is_active', True)
        )
        user.set_password(validated_data['password'])
        user.save()
        return user
    def update(self, instance, validated_data):
        update_fields = []
        for field in [
            'id', 'first_name', 'last_name', 'username', 'email',
            'password', 'insert_date', 'update_date', 'rol', 'is_active'
        ]:
            if field in validated_data:
                setattr(instance, field, validated_data[field])
                update_fields.append(field)
        if 'password' in validated_data:
            instance.set_password(validated_data['password'])
            update_fields.append('password')
        if update_fields:
            instance.update_date = timezone.now()
            instance.save(update_fields=update_fields)
        return instance

class PATCHUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ['first_name', 'last_name', 'email', 'password', 'is_active']
        extra_kwargs = {
            'password': {'write_only': True, 'required': False},
            'email': {'required': False},
            'is_active': {'required': False}
        }
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance