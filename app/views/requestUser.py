from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import send_mail
from app.serializers.requestUser import UserRequestSerializer

class UserRequestView(APIView):
    def post(self, request):
        serializer = UserRequestSerializer(data=request.data)
        if serializer.is_valid():
            nombre = serializer.validated_data['nombre']
            apellido = serializer.validated_data['apellido']
            correo = serializer.validated_data['correo']
            username = serializer.validated_data['username']

            send_mail(
                subject="Nueva solicitud de usuario",
                message=f"El usuario {nombre} {apellido} ({correo}, {username}) solicita acceso.",
                from_email=None,
                recipient_list=["fumigacionesolivagomez@gmail.com"],
                fail_silently=False,
            )
            return Response({"message": "Solicitud enviada. El administrador revisará tu petición."}, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)