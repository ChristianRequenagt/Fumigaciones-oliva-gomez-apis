from rest_framework import viewsets
#Model
from app.models import Products
#Serializers
from app.serializers.products import ProductSerializer, POSTProductSerializer

from app.permissions import IsRole

class ProductView(viewsets.ModelViewSet):
    queryset = Products.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return POSTProductSerializer
        else:
            return ProductSerializer