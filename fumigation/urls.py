"""
URL configuration for fumigation project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import routers

# Swagger/OpenAPI imports
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

#View PlagueType
from app.views.FumigationsRequest import FumigationRequestView
from app.views.plagueType import PlagueTypeView
from app.views.productType import ProductTypeView
from app.views.plagues import PlagueView
from app.views.products import ProductView
from app.views.profile import UserProfileView
from app.views.requestUser import UserRequestView
from app.views.status import StatusView
from app.views.controlMethods import ControlMethodView
from app.views.controlForm import controlView
from app.views.roles import RolesView
from app.views.users import UserView, LoginView
from app.views.consumeHistory import ConsumeHistoryView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from app.views.token import MyTokenObtainPairView
from app.views.userProfile import UserProfileView

#router
router = routers.DefaultRouter()

router.register('plagueType/list', PlagueTypeView, basename='plagueType')
router.register('productType/list', ProductTypeView, basename= 'productType')
router.register('plague', PlagueView, basename= 'plague')
router.register('product', ProductView, basename= 'product')
router.register('status', StatusView, basename= 'status')
router.register('controlMethod', ControlMethodView, basename= 'controlMethod')
router.register('controlForm', controlView, basename= 'controlForm')
router.register('roles', RolesView, basename= 'roles')
router.register('users', UserView, basename='user')
router.register('history', ConsumeHistoryView, basename='consumeHistory')
router.register('fumigationRequest', FumigationRequestView, basename='fumigationRequest')

# Swagger/OpenAPI schema view
schema_view = get_schema_view(
    openapi.Info(
        title="Fumigation API",
        default_version='v1',
        description="Documentación interactiva de la API de Fumigación",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="soporte@fumigation.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('', include(router.urls)),
    path('admin/', admin.site.urls),
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('api/token/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'), 
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/user/profile/', UserProfileView.as_view(), name='user-profile'),
    path('api/request/user/', UserRequestView.as_view(), name='user-request'),
    path('api/user/profile/', UserProfileView.as_view(), name='user-profile'),
]
