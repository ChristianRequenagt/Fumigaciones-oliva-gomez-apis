from rest_framework import serializers
from app.models import ConsumeHistory

class ConsumeHistorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    product_type_name = serializers.CharField(source='product.product_type.product_type_name', read_only=True)
    client_name = serializers.SerializerMethodField()
    client_lastname = serializers.SerializerMethodField()

    class Meta:
        model = ConsumeHistory
        fields = [
            'id',
            'product_name',
            'product_type_name',
            'used_stock',
            'insert_date',
            'client_name',
            'client_lastname',
        ]
        read_only_fields = ['insert_date']

    def get_client_name(self, instance):
        return instance.fumigation.client.first_name if instance.fumigation and instance.fumigation.client else None

    def get_client_lastname(self, instance):
        return instance.fumigation.client.last_name if instance.fumigation and instance.fumigation.client else None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['insert_date'] = instance.insert_date.strftime('%Y-%m-%d') if instance.insert_date else 'NA'
        return data


class ConsumeHistoryReportSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    product_type = serializers.CharField(source='product.product_type.product_type_name', read_only=True)
    product_price = serializers.FloatField(source='product.price', read_only=True)
    product_provider = serializers.CharField(source='product.provider', read_only=True)
    fumigation_id = serializers.IntegerField(source='fumigation.id', read_only=True)
    fumigation_client = serializers.SerializerMethodField()
    fumigation_address = serializers.CharField(source='fumigation.address', read_only=True)
    fumigation_date = serializers.DateTimeField(source='fumigation.requested_date', read_only=True)
    total_cost = serializers.SerializerMethodField()
    
    class Meta:
        model = ConsumeHistory
        fields = [
            'id', 'used_stock', 'remaining_stock', 'insert_date',
            'product_name', 'product_type', 'product_price', 'product_provider',
            'fumigation_id', 'fumigation_client', 'fumigation_address', 
            'fumigation_date', 'total_cost'
        ]
    
    def get_fumigation_client(self, obj):
        if obj.fumigation:
            return f"{obj.fumigation.client.first_name} {obj.fumigation.client.last_name}"
        return 'N/A'
    
    def get_total_cost(self, obj):
        if obj.product and obj.product.price and obj.used_stock:
            return float(obj.used_stock) * obj.product.price
        return 0.0