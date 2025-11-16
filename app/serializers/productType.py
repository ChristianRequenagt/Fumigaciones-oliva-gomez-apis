from rest_framework import serializers
#Model
from app.models import ProductType


#Basic serializer for the model, using ModelSerializer
class ProductTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductType
        fields = ['id', 'product_type_name']
