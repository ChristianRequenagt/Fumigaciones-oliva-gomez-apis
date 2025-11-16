from rest_framework import viewsets
#Models
from app.models import ProductType
#Serializers
from app.permissions import IsRole
from app.serializers.productType import ProductTypeSerializer

#serializers for views, using ModelViewSet

class ProductTypeView(viewsets.ModelViewSet):
    queryset = ProductType.objects.all()
    serializer_class = ProductTypeSerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]
