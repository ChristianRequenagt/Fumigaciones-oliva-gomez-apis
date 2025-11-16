from rest_framework import serializers
from app.models import ControlForm, ConsumeHistory
from .products import ProductSerializer
from .plagues import GETPlagueSerializer
from .controlMethods import ControlMethodsSerializer
from .status import StatusSerializer
from django.db import transaction


#Basic serializer for each model, using ModelSerializer

class controlMethodSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=False, read_only=True)
    plague = GETPlagueSerializer(many=False, read_only=True)
    control_method = ControlMethodsSerializer(many=False, read_only=True)
    status = StatusSerializer(many=False, read_only=True)

    class Meta:
        model = ControlForm
        fields = ['id','client_name', 'client_phone', 'client_dpi', 'fumigation_date', 'destination_place', 'insert_date', 'total_products', 'plague', 'products', 'control_method', 'status'] 
        read_only_fields = ['products', 'plague', 'control_method', 'status', 'insert_date']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['products'] = ProductSerializer(instance.products).data
        data['plague'] = GETPlagueSerializer(instance.plague).data
        data['control_method'] = ControlMethodsSerializer(instance.control_method).data
        data['status'] = StatusSerializer(instance.status).data
        data['insert_date'] = instance.insert_date.strftime('%Y-%m-%d') if instance.insert_date is not None else 'NA'
        return data
    
class POSTTcontrolMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = ControlForm
        fields = ['client_name', 'client_phone', 'client_dpi', 'fumigation_date', 'destination_place', 'insert_date', 'total_products', 'plague', 'products', 'control_method', 'status'] 
        read_only_fields = ['insert_date']

    #Validar si el stock es suficiente
    def validate(self, data):
        product = data['products']  # Obtener el producto seleccionado
        total_products = data['total_products']  # Cantidad de productos requeridos

        # Verificar si hay suficiente stock
        if product.stock < total_products:
            raise serializers.ValidationError("Error: Not enough stock for the selected product.")

        return data

    def create(self, validated_data):
        product = validated_data['products']
        total_products = validated_data['total_products']

        # Ejecutar todo dentro de una transacción
        with transaction.atomic():
            # Restar el stock
            product.stock -= total_products
            product.save()

            # Insertar registro en ConsumeHistory
            ConsumeHistory.objects.create(
                product=product,
                used_stock=total_products
            )

            # Crear el registro de ControlForm
            control_form = ControlForm.objects.create(**validated_data)

        return control_form



