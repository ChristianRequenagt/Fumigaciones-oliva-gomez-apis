from rest_framework import serializers

class UserRequestSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=100)
    apellido = serializers.CharField(max_length=100)
    correo = serializers.EmailField()
    username = serializers.CharField(max_length=150)