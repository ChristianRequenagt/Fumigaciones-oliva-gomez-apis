from rest_framework import viewsets
#Serializer
from app.serializers.roles import RolesSerializer
#Model
from app.models import Roles

class RolesView(viewsets.ModelViewSet):
    queryset = Roles.objects.all()
    serializer_class = RolesSerializer