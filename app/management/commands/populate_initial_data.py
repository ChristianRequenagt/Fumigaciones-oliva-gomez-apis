from django.core.management.base import BaseCommand
from django.db import transaction
from app.models import PlagueType, ProductType, Roles, ControlMethods, Status, Users


class Command(BaseCommand):
    help = 'Popula la base de datos con datos iniciales de catálogos y usuario administrador'

    def add_arguments(self, parser):
        parser.add_argument(
            '--admin-email',
            type=str,
            default='admin@fumigation.com',
            help='Email del usuario administrador'
        )
        parser.add_argument(
            '--admin-password',
            type=str,
            default='admin123',
            help='Contraseña del usuario administrador'
        )

    def handle(self, *args, **options):
        with transaction.atomic():
            self.stdout.write(
                self.style.SUCCESS('🚀 Iniciando población de datos iniciales...')
            )

            # 1. Crear tipos de plaga
            self.create_plague_types()
            
            # 2. Crear tipos de producto
            self.create_product_types()
            
            # 3. Crear roles
            self.create_roles()
            
            # 4. Crear métodos de control
            self.create_control_methods()
            
            # 5. Crear estados
            self.create_status()
            
            # 6. Crear usuario administrador
            self.create_admin_user(options['admin_email'], options['admin_password'])

            self.stdout.write(
                self.style.SUCCESS('✅ ¡Datos iniciales creados exitosamente!')
            )

    def create_plague_types(self):
        """Crear tipos de plaga"""
        plague_types = [
            'Insectos voladores',      # Moscas, mosquitos, avispas, etc.
            'Insectos rastreros',      # Cucarachas, hormigas, etc.
            'Roedores',               # Ratas, ratones
            'Arácnidos',              # Arañas, alacranes, ácaros
            'Insectos de productos',  # Gorgojos, polillas de granos
            'Insectos chupadores',     # Chinches, pulgas, piojos
            'Insectos xilófagos',      # Termitas, carcomas
            'Ectoparásitos',          # Pulgas, garrapatas, piojos
            'Plagas urbanas',         # Palomas, murciélagos
            'Hongos y microorganismos' # Moho, bacterias, virus
        ]
        
        created_count = 0
        for plague_type_name in plague_types:
            plague_type, created = PlagueType.objects.get_or_create(
                plague_type_name=plague_type_name
            )
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Tipo de plaga creado: {plague_type_name}')
            else:
                self.stdout.write(f'  - Tipo de plaga ya existe: {plague_type_name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'📋 Tipos de plaga: {created_count} creados, {len(plague_types) - created_count} ya existían')
        )

    def create_product_types(self):
        """Crear tipos de producto"""
        product_types = [
            'Insecticida',
            'Rodenticida',
            'Fungicida',
            'Herbicida',
            'Acaricida',
            'Larvicida',
            'Repelente',
            'Cebo',
            'Trampa',
            'Desinfectante'
        ]
        
        created_count = 0
        for product_type_name in product_types:
            product_type, created = ProductType.objects.get_or_create(
                product_type_name=product_type_name
            )
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Tipo de producto creado: {product_type_name}')
            else:
                self.stdout.write(f'  - Tipo de producto ya existe: {product_type_name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'🧪 Tipos de producto: {created_count} creados, {len(product_types) - created_count} ya existían')
        )

    def create_roles(self):
        """Crear roles del sistema"""
        roles = [
            'Administrador',
            'Fumigador', 
            'Cliente'
        ]
        
        created_count = 0
        for rol_name in roles:
            role, created = Roles.objects.get_or_create(
                rol_name=rol_name
            )
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Rol creado: {rol_name}')
            else:
                self.stdout.write(f'  - Rol ya existe: {rol_name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'👥 Roles: {created_count} creados, {len(roles) - created_count} ya existían')
        )

    def create_control_methods(self):
        """Crear métodos de control"""
        control_methods = [
            'Fumigación',
            'Aspersión',
            'Nebulización',
            'Espolvoreo',
            'Cebado',
            'Trampeo',
            'Control biológico',
            'Control físico',
            'Termonebulización',
            'Gel antiplagas'
        ]
        
        created_count = 0
        for method_name in control_methods:
            method, created = ControlMethods.objects.get_or_create(
                control_method_name=method_name
            )
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Método de control creado: {method_name}')
            else:
                self.stdout.write(f'  - Método de control ya existe: {method_name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'🎯 Métodos de control: {created_count} creados, {len(control_methods) - created_count} ya existían')
        )

    def create_status(self):
        """Crear estados del sistema"""
        statuses = [
            'REQUESTED',      # Solicitado
            'SCHEDULED',      # Programado
            'IN_PROGRESS',    # En progreso
            'COMPLETED',      # Completado
            'CANCELLED',      # Cancelado
            'PENDING',        # Pendiente
            'APPROVED',       # Aprobado
            'REJECTED'        # Rechazado
        ]
        
        created_count = 0
        for status_name in statuses:
            status_obj, created = Status.objects.get_or_create(
                status_name=status_name
            )
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Estado creado: {status_name}')
            else:
                self.stdout.write(f'  - Estado ya existe: {status_name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'📊 Estados: {created_count} creados, {len(statuses) - created_count} ya existían')
        )

    def create_admin_user(self, email, password):
        """Crear usuario administrador"""
        try:
            # Obtener el rol de administrador
            admin_role = Roles.objects.get(rol_name='Administrador')
            
            # Verificar si ya existe un usuario con ese email
            if Users.objects.filter(email=email).exists():
                self.stdout.write(
                    self.style.WARNING(f'⚠️  Usuario administrador ya existe: {email}')
                )
                return
            
            # Crear usuario administrador
            admin_user = Users.objects.create_user(
                username=email.split('@')[0],  # usar parte antes del @ como username
                email=email,
                password=password,
                first_name='Administrador',
                last_name='Sistema',
                rol=admin_role,
                is_staff=True,
                is_superuser=True,
                is_active=True
            )
            
            self.stdout.write(
                self.style.SUCCESS(f'👤 Usuario administrador creado: {email}')
            )
            self.stdout.write(f'   📧 Email: {email}')
            self.stdout.write(f'   🔑 Contraseña: {password}')
            self.stdout.write(f'   🛡️  Rol: Administrador')
            self.stdout.write(f'   ⚡ Staff: Sí')
            
        except Roles.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('❌ Error: No se encontró el rol "Administrador". Ejecute primero la creación de roles.')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error creando usuario administrador: {str(e)}')
            )