from rest_framework import serializers
from app.models import FumigationRequest, Status, Products, ConsumeHistory

import logging
logger = logging.getLogger("fumigation_serializer")

class FumigationRequestSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.first_name', read_only=True)
    client_lastname = serializers.CharField(source='client.last_name', read_only=True)
    plague_name = serializers.CharField(source='plague.plague_name', read_only=True)
    product_name = serializers.CharField(source='product_suggested.product_name', read_only=True, default=None)
    product_type_name = serializers.CharField(source='product_suggested.product_type.product_type_name', read_only=True, default=None)
    status_name = serializers.CharField(source='status.status_name', read_only=True)
    product_used = serializers.DecimalField(max_digits=8, decimal_places=2, required=False, allow_null=True)
    status = serializers.PrimaryKeyRelatedField(
        queryset=Status.objects.all(),
        required=False,
        allow_null=True
    )
    product_suggested = serializers.PrimaryKeyRelatedField(
        queryset=Products.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = FumigationRequest
        fields = [
            'id', 'client', 'client_name', 'client_lastname',
            'requested_date', 'scheduled_date', 'address', 'plague', 'plague_name',
            'product_suggested', 'product_name', 'product_type_name', 'product_used',
            'temperature', 'status', 'status_name',
            'notes', 'insert_date', 'update_date'
        ]
        read_only_fields = ('id', 'client', 'insert_date', 'update_date')

    def create(self, validated_data):
        request = self.context.get('request')
        logger.info(f"[CREATE] validated_data: {validated_data}")
        if request and not validated_data.get('client'):
            validated_data['client'] = request.user
        if not validated_data.get('status'):
            validated_data['status'] = Status.objects.get(status_name='REQUESTED')
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        es_cliente = False
        if user and hasattr(user, 'rol') and getattr(user.rol, 'rol_name', '').lower() == 'cliente':
            es_cliente = True

        prev_status = instance.status.status_name if instance.status else None

        if es_cliente:
            validated_data.pop('status', None)
            validated_data.pop('product_suggested', None)
            validated_data.pop('notes', None)

        result = super().update(instance, validated_data)

        new_status = validated_data.get('status').status_name if validated_data.get('status') else result.status.status_name
        if (
            new_status == 'COMPLETED' and
            prev_status != 'COMPLETED'
        ):
            if not ConsumeHistory.objects.filter(fumigation=result).exists():
                product = result.product_suggested
                used_stock = result.product_used

                if product and used_stock is not None:
                    product.stock = (product.stock or 0) - float(used_stock)
                    product.save(update_fields=['stock'])

                ConsumeHistory.objects.create(
                    product=product,
                    used_stock=used_stock,
                    remaining_stock=None, 
                    fumigation=result
            )
        return result

    def to_representation(self, instance):
        data = super().to_representation(instance)
        return data


class FumigationReportSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()
    client_email = serializers.CharField(source='client.email', read_only=True)
    client_phone = serializers.SerializerMethodField()
    plague_name = serializers.CharField(source='plague.plague_name', read_only=True)
    plague_type = serializers.CharField(source='plague.plague_type.plague_type_name', read_only=True)
    product_suggested_name = serializers.CharField(source='product_suggested.product_name', read_only=True)
    product_suggested_price = serializers.FloatField(source='product_suggested.price', read_only=True)
    product_type_name = serializers.CharField(source='product_suggested.product_type.product_type_name', read_only=True)
    status_name = serializers.CharField(source='status.status_name', read_only=True)
    total_cost = serializers.SerializerMethodField()
    
    class Meta:
        model = FumigationRequest
        fields = [
            'id', 'client_name', 'client_email', 'client_phone',
            'requested_date', 'address', 'plague_name', 'plague_type',
            'product_suggested_name', 'product_type_name', 'product_suggested_price', 
            'product_used', 'temperature', 'status_name', 'notes', 
            'total_cost', 'insert_date'
        ]
    
    def get_client_name(self, obj):
        return f"{obj.client.first_name} {obj.client.last_name}"
    
    def get_client_phone(self, obj):
        # Si tienes un campo phone en Users, úsalo, sino retorna el email
        return getattr(obj.client, 'phone', obj.client.email)
    
    def get_total_cost(self, obj):
        if obj.product_suggested and obj.product_suggested.price and obj.product_used:
            return float(obj.product_used) * obj.product_suggested.price
        return 0.0