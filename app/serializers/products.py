from rest_framework import serializers
from django.utils import timezone
#Necesary models: product_type
from app.models import Products
#Serializing ProductType
from .productType import ProductTypeSerializer


#Basic serializer for each model, using ModelSerializer

class ProductSerializer(serializers.ModelSerializer):
    product_type = ProductTypeSerializer(many=False, read_only=True)

    class Meta:
        model =  Products
        fields = ['id', 'product_name','price', 'stock', 
                    'product_type', 'price', 'is_active', 'insert_date', 'update_date', 'provider']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['product_type'] = ProductTypeSerializer(instance.product_type).data
        return data
    
class POSTProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Products
        fields = ['product_name', 'price', 'stock', 'product_type', 'provider', 'price']
        
    def create(self, validated_data):
        # El campo id se genera automáticamente
        # insert_date se establece con auto_now=True
        return Products.objects.create(**validated_data)
    
    def update(self, instance, validated_data):
        # Actualizar el update_date manualmente
        instance.update_date = timezone.now()
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance