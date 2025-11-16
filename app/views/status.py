from rest_framework import viewsets
#Serializer
from app.serializers.status import StatusSerializer
#Model
from app.models import Status

class StatusView(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer