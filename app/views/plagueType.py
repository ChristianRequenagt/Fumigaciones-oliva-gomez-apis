from rest_framework import viewsets
#Model
from app.models import PlagueType
#Serializer
from app.permissions import IsRole
from app.serializers.plagueType import PlagueTypeSerializer

class PlagueTypeView(viewsets.ModelViewSet):
    queryset = PlagueType.objects.all()
    serializer_class = PlagueTypeSerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]