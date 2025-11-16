from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Agrega el rol al token
        token['rol'] = user.rol.rol_name if user.rol else None
        token['email'] = user.email
        return token