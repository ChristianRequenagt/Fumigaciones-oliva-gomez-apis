from rest_framework import viewsets
#Model
from app.models import Users
#Serializer
from app.permissions import IsRole
from app.serializers.users import GETUsersSerializer, PATCHUsersSerializer, POSTUsersSerializer

from rest_framework import status
from rest_framework.views import APIView

from django.contrib.auth import authenticate
from rest_framework.response import Response

class UserView(viewsets.ModelViewSet):
    queryset = Users.objects.all()
    serializer_class = GETUsersSerializer
    permission_classes = [IsRole.with_role('Administrador')]

    def get_serializer_class(self):
        if self.action == 'list':
            return GETUsersSerializer
        if self.action == 'create':
            return POSTUsersSerializer
        if self.action in ['partial_update', 'update']:
            return PATCHUsersSerializer
        return GETUsersSerializer
        

class LoginView (APIView):
    permission_classes = []
    
    def post (self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        user = authenticate(email = email, password = password)
        if user:
            return Response(
                {'token': user.auth_token.key}
            )
        else:
            return Response(
                {'error': 'Credenciales inválidas. Inicie sesión.'},
                status= status.HTTP_400_BAD_REQUEST
            )