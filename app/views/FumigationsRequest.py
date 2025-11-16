from requests import request
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from django.utils import timezone
from datetime import datetime
import json

# Para PDF
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

# Para Excel
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import io

from app.models import FumigationRequest
from app.serializers.FumigationsRequest import FumigationRequestSerializer, FumigationReportSerializer

class IsOwnerOrAdminOrFumigator(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if hasattr(user, 'rol') and user.rol.rol_name.lower() in ['administrador', 'fumigador']:
            return True
        return obj.client == user

class FumigationRequestView(viewsets.ModelViewSet):
    queryset = FumigationRequest.objects.select_related(
        'client', 'plague', 'product_suggested', 'status', 'plague__plague_type'
    ).all().order_by('-insert_date')
    serializer_class = FumigationRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdminOrFumigator]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'rol') and user.rol.rol_name.lower() in ['administrador', 'fumigador']:
            return FumigationRequest.objects.select_related(
                'client', 'plague', 'product_suggested', 'status', 'plague__plague_type'
            ).all().order_by('-insert_date')
        return FumigationRequest.objects.select_related(
            'client', 'plague', 'product_suggested', 'status', 'plague__plague_type'
        ).filter(client=user).order_by('-insert_date')

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)

    def get_filtered_queryset(self, request):
        """Método auxiliar para obtener queryset filtrado"""
        queryset = self.get_queryset()
        
        # Filtros opcionales
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        status_filter = request.query_params.get('status')
        client_id = request.query_params.get('client_id')
        scheduled_start = request.query_params.get('scheduled_start')
        scheduled_end = request.query_params.get('scheduled_end')
        
        if start_date:
            try:
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                queryset = queryset.filter(requested_date__date__gte=start_date)
            except ValueError:
                return None, {'error': 'Formato de fecha inválido para start_date. Use YYYY-MM-DD'}
        
        if end_date:
            try:
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                queryset = queryset.filter(requested_date__date__lte=end_date)
            except ValueError:
                return None, {'error': 'Formato de fecha inválido para end_date. Use YYYY-MM-DD'}
        
        if status_filter:
            queryset = queryset.filter(status__status_name__icontains=status_filter)
            
        if client_id:
            queryset = queryset.filter(client__id=client_id)
        
        if scheduled_start:
            try:
                scheduled_start = datetime.strptime(scheduled_start, '%Y-%m-%d').date()
                queryset = queryset.filter(scheduled_date__date__gte=scheduled_start)
            except ValueError:
                return None, {'error': 'Formato de fecha inválido para scheduled_start. Use YYYY-MM-DD'}
        if scheduled_end:
            try:
                scheduled_end = datetime.strptime(scheduled_end, '%Y-%m-%d').date()
                queryset = queryset.filter(scheduled_date__date__lte=scheduled_end)
            except ValueError:
                return None, {'error': 'Formato de fecha inválido para scheduled_end. Use YYYY-MM-DD'}

        return queryset, None


    @action(detail=False, methods=['get'], url_path='reports/json')
    def fumigation_reports_json(self, request):
        """
        Endpoint: GET /fumigationRequest/reports/json/
        Genera reportes de fumigaciones en formato JSON
        Parámetros opcionales:
        - start_date: YYYY-MM-DD
        - end_date: YYYY-MM-DD
        - status: nombre del estado
        - client_id: ID del cliente
        """
        queryset, error = self.get_filtered_queryset(request)
        if error:
            return Response(error, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = FumigationReportSerializer(queryset, many=True)
        
        # Calcular estadísticas
        total_cost = sum([item['total_cost'] for item in serializer.data])
        
        report_data = {
            'report_generated_at': timezone.now(),
            'total_fumigations': queryset.count(),
            'total_cost': total_cost,
            'filters_applied': {
                'start_date': request.query_params.get('start_date'),
                'end_date': request.query_params.get('end_date'),
                'status': request.query_params.get('status'),
                'client_id': request.query_params.get('client_id'),
            },
            'fumigations': serializer.data
        }
        
        return Response(report_data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='reports/pdf')
    def fumigation_reports_pdf(self, request):
        """
        Endpoint: GET /fumigationRequest/reports/pdf/
        Genera reportes de fumigaciones en formato PDF
        """
        queryset, error = self.get_filtered_queryset(request)
        if error:
            return Response(error, status=status.HTTP_400_BAD_REQUEST)
        
        # Crear buffer para el PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        # Estilos
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=1  # Center
        )
        
        # Título
        title = Paragraph("Reporte de Fumigaciones", title_style)
        elements.append(title)
        
        # Calcular estadísticas
        total_cost = sum([float(item.product_used) * item.product_suggested.price 
                         for item in queryset 
                         if item.product_suggested and item.product_suggested.price and item.product_used])
        
        # Información del reporte
        report_info = f"""
        <para>
        <b>Fecha de generación:</b> {timezone.now().strftime('%d/%m/%Y %H:%M')}<br/>
        <b>Total de fumigaciones:</b> {queryset.count()}<br/>
        <b>Costo total:</b> Q{total_cost:.2f}<br/>
        </para>
        """
        elements.append(Paragraph(report_info, styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Preparar datos para la tabla
        data = [['ID', 'Cliente', 'Fecha', 'Dirección', 'Plaga', 'Producto', 'Estado']]
        
        for fumigation in queryset:
            data.append([
                str(fumigation.id),
                f"{fumigation.client.first_name} {fumigation.client.last_name}",
                fumigation.requested_date.strftime('%d/%m/%Y'),
                fumigation.address[:30] + '...' if len(fumigation.address) > 30 else fumigation.address,
                fumigation.plague.plague_name,
                fumigation.product_suggested.product_name if fumigation.product_suggested else 'N/A',
                fumigation.status.status_name,
            ])
        
        # Crear tabla
        table = Table(data, colWidths=[0.8*inch, 1.5*inch, 1*inch, 2*inch, 1.2*inch, 1.2*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        # Construir PDF
        doc.build(elements)
        
        # Preparar respuesta
        buffer.seek(0)
        response = HttpResponse(buffer.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="reporte_fumigaciones_{timezone.now().strftime("%Y%m%d_%H%M")}.pdf"'
        
        return response

    @action(detail=False, methods=['get'], url_path='reports/excel')
    def fumigation_reports_excel(self, request):
        """
        Endpoint: GET /fumigationRequest/reports/excel/
        Genera reportes de fumigaciones en formato Excel
        """
        queryset, error = self.get_filtered_queryset(request)
        if error:
            return Response(error, status=status.HTTP_400_BAD_REQUEST)
        
        # Crear workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Reporte Fumigaciones"
        
        # Estilos
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        center_alignment = Alignment(horizontal="center", vertical="center")
        
        # Encabezados
        headers = [
            'ID', 'Cliente', 'Email', 'Fecha Solicitada', 'Dirección', 
            'Plaga', 'Tipo de Plaga', 'Producto Sugerido', 'Tipo Producto',
            'Precio Producto', 'Cantidad Usada', 'Costo Total', 'Temperatura', 
            'Estado', 'Notas', 'Fecha Creación'
        ]
        
        # Escribir encabezados
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_alignment
        
        # Escribir datos
        for row, fumigation in enumerate(queryset, 2):
            cost = (float(fumigation.product_used) * fumigation.product_suggested.price 
                   if fumigation.product_suggested and fumigation.product_suggested.price and fumigation.product_used 
                   else 0)
            
            ws.cell(row=row, column=1, value=fumigation.id)
            ws.cell(row=row, column=2, value=f"{fumigation.client.first_name} {fumigation.client.last_name}")
            ws.cell(row=row, column=3, value=fumigation.client.email)
            ws.cell(row=row, column=4, value=fumigation.requested_date.strftime('%d/%m/%Y %H:%M'))
            ws.cell(row=row, column=5, value=fumigation.address)
            ws.cell(row=row, column=6, value=fumigation.plague.plague_name)
            ws.cell(row=row, column=7, value=fumigation.plague.plague_type.plague_type_name)
            ws.cell(row=row, column=8, value=fumigation.product_suggested.product_name if fumigation.product_suggested else 'N/A')
            ws.cell(row=row, column=9, value=fumigation.product_suggested.product_type.product_type_name if fumigation.product_suggested else 'N/A')
            ws.cell(row=row, column=10, value=fumigation.product_suggested.price if fumigation.product_suggested else 0)
            ws.cell(row=row, column=11, value=float(fumigation.product_used) if fumigation.product_used else 0)
            ws.cell(row=row, column=12, value=cost)
            ws.cell(row=row, column=13, value=fumigation.temperature if fumigation.temperature else 0)
            ws.cell(row=row, column=14, value=fumigation.status.status_name)
            ws.cell(row=row, column=15, value=fumigation.notes or '')
            ws.cell(row=row, column=16, value=fumigation.insert_date.strftime('%d/%m/%Y %H:%M'))
        
        # Ajustar ancho de columnas
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 15
        
        # Guardar en buffer
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        # Preparar respuesta
        response = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="reporte_fumigaciones_{timezone.now().strftime("%Y%m%d_%H%M")}.xlsx"'
        
        return response