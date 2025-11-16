from rest_framework import viewsets
#Model
from app.models import Plagues
#Serializers
from app.permissions import IsRole
from app.serializers.plagues import GETPlagueSerializer, POSTPlagueSerializer

class PlagueView(viewsets.ModelViewSet):
    queryset = Plagues.objects.all()
    serializer_class = GETPlagueSerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador', 'Cliente'])]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return GETPlagueSerializer
        else:
            return POSTPlagueSerializer