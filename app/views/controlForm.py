from rest_framework import viewsets
#Model
from app.models import ControlForm
#Serializers
from app.permissions import IsRole
from app.serializers.controlForm import controlMethodSerializer, POSTTcontrolMethodSerializer


class controlView(viewsets.ModelViewSet):
    queryset = ControlForm.objects.all()
    serializer_class = controlMethodSerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]

    def get_serializer_class(self):
        if self.action == 'list':
            return controlMethodSerializer
        else:
            return POSTTcontrolMethodSerializer

