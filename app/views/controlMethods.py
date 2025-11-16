from rest_framework import viewsets
#Serializer
from app.permissions import IsRole
from app.serializers.controlMethods import ControlMethodsSerializer
#Model
from app.models import ControlMethods

class ControlMethodView(viewsets.ModelViewSet):
    queryset = ControlMethods.objects.all()
    serializer_class = ControlMethodsSerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]