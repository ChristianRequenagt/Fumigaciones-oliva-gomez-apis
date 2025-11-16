# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.contrib.auth.models import AbstractUser


class ConsumeHistory(models.Model):
    id = models.BigAutoField(primary_key=True)
    used_stock = models.DecimalField(max_digits=8, decimal_places=2) 
    insert_date = models.DateTimeField(auto_now=True)
    product = models.ForeignKey('Products', models.DO_NOTHING)
    remaining_stock = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True) 
    fumigation = models.ForeignKey('FumigationRequest', models.DO_NOTHING, blank=True, null=True) 

    class Meta:
        db_table = 'consume_history'

class ControlForm(models.Model):
    id = models.BigAutoField(primary_key=True)
    client_name = models.CharField(max_length=50)
    client_phone = models.CharField(max_length=10, blank=True, null=True)
    client_dpi = models.CharField(max_length=25)
    fumigation_date = models.DateTimeField()
    destination_place = models.CharField(max_length=100)
    insert_date = models.DateTimeField(auto_now=True)
    total_products = models.IntegerField(blank=True, null=True)
    plague = models.ForeignKey('Plagues', models.DO_NOTHING)
    products = models.ForeignKey('Products', models.DO_NOTHING)
    control_method = models.ForeignKey('ControlMethods', models.DO_NOTHING)
    status = models.ForeignKey('Status', models.DO_NOTHING)

    class Meta:
        db_table = 'control_form'


class ControlMethods(models.Model):
    id = models.BigAutoField(primary_key=True)
    control_method_name = models.CharField(max_length=25)

    class Meta:
        db_table = 'control_methods'


class PlagueType(models.Model):
    id = models.BigAutoField(primary_key=True)
    plague_type_name = models.CharField(max_length=25)

    class Meta:
        db_table = 'plague_type'


class Plagues(models.Model):
    id = models.BigAutoField(primary_key=True)
    plague_name = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    insert_date = models.DateTimeField(auto_now=True)
    plague_type = models.ForeignKey(PlagueType, models.DO_NOTHING)
    recommended_products = models.ManyToManyField('Products', blank=True, related_name='recommended_for_plagues')

    class Meta:
        db_table = 'plagues'


class ProductType(models.Model):
    id = models.BigAutoField(primary_key=True)
    product_type_name = models.CharField(max_length=50)

    class Meta:
        db_table = 'product_type'


class Products(models.Model):
    id = models.BigAutoField(primary_key=True)
    product_name = models.CharField(max_length=25)
    stock = models.IntegerField(blank=True, null=True)
    product_type = models.ForeignKey(ProductType, models.DO_NOTHING)
    price = models.FloatField(null=True)
    provider = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    insert_date = models.DateTimeField(auto_now=True)
    update_date = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'products'


class Roles(models.Model):
    id = models.BigAutoField(primary_key=True)
    rol_name = models.CharField(max_length=25, blank=True, null=True)
    insert_date = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'roles'


class Status(models.Model):
    id = models.BigAutoField(primary_key=True)
    status_name = models.CharField(max_length=25)

    class Meta:
        db_table = 'status'


class Users(AbstractUser):
    id = models.BigAutoField(primary_key=True)
    first_name = models.CharField(max_length=25)
    last_name = models.CharField(max_length=25)
    email = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=225)
    insert_date = models.DateTimeField(auto_now=True)
    update_date = models.DateTimeField(blank=True, null=True)
    rol = models.ForeignKey(Roles, models.DO_NOTHING)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'users'

class FumigationRequest(models.Model):
    id = models.BigAutoField(primary_key=True)
    client = models.ForeignKey('Users', models.DO_NOTHING, related_name='fumigation_requests')
    requested_date = models.DateTimeField()
    address = models.CharField(max_length=150) 
    plague = models.ForeignKey('Plagues', models.DO_NOTHING)
    product_suggested = models.ForeignKey('Products', models.DO_NOTHING, blank=True, null=True) 
    temperature = models.FloatField(blank=True, null=True) 
    status = models.ForeignKey('Status', models.DO_NOTHING)  
    notes = models.TextField(blank=True, null=True)
    insert_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)
    product_used = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    scheduled_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'fumigation_request'