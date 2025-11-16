from rest_framework import serializers
from app.models import Plagues, Products
from .plagueType import PlagueTypeSerializer

# Serializer básico para productos (puedes expandirlo si quieres más info)
class ProductSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Products
        fields = ['id', 'product_name']

class GETPlagueSerializer(serializers.ModelSerializer):
    plague_type = PlagueTypeSerializer(many=False, read_only=True)
    recommended_products = ProductSimpleSerializer(many=True, read_only=True)

    class Meta:
        model = Plagues
        fields = [
            'id', 'plague_name', 'description', 'insert_date',
            'plague_type', 'recommended_products'
        ]
        read_only_fields = ['insert_date']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['plague_type'] = PlagueTypeSerializer(instance.plague_type).data
        data['insert_date'] = instance.insert_date.strftime('%Y-%m-%d') if instance.insert_date is not None else 'NA'
        return data

class POSTPlagueSerializer(serializers.ModelSerializer):
    recommended_products = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Products.objects.all(), required=False
    )
    class Meta:
        model = Plagues
        fields = ['id', 'plague_name', 'description', 'insert_date', 'plague_type', 'recommended_products']
        read_only_fields = ['insert_date']