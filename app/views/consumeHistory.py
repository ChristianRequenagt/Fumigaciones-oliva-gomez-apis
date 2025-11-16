from rest_framework import viewsets, status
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

#Serializer
from app.permissions import IsRole
from app.serializers.consumeHistory import ConsumeHistorySerializer, ConsumeHistoryReportSerializer
#Model
from app.models import ConsumeHistory

class ConsumeHistoryView(viewsets.ModelViewSet):
    queryset = ConsumeHistory.objects.select_related(
        'product', 'product__product_type', 'fumigation', 'fumigation__client'
    ).all()
    serializer_class = ConsumeHistorySerializer
    permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]

    def get_filtered_queryset(self, request):
        """Método auxiliar para obtener queryset filtrado"""
        queryset = self.get_queryset()
        
        # Filtros opcionales
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        product_id = request.query_params.get('product_id')
        fumigation_id = request.query_params.get('fumigation_id')
        product_type = request.query_params.get('product_type')
        
        if start_date:
            try:
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                queryset = queryset.filter(insert_date__date__gte=start_date)
            except ValueError:
                return None, {'error': 'Formato de fecha inválido para start_date. Use YYYY-MM-DD'}
        
        if end_date:
            try:
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                queryset = queryset.filter(insert_date__date__lte=end_date)
            except ValueError:
                return None, {'error': 'Formato de fecha inválido para end_date. Use YYYY-MM-DD'}
        
        if product_id:
            queryset = queryset.filter(product__id=product_id)
            
        if fumigation_id:
            queryset = queryset.filter(fumigation__id=fumigation_id)
            
        if product_type:
            queryset = queryset.filter(product__product_type__product_type_name__icontains=product_type)

        return queryset, None

    @action(detail=False, methods=['get'], url_path='reports/json')
    def consume_history_reports_json(self, request):
        """
        Endpoint: GET /history/reports/json/
        Genera reportes de historial de consumo en formato JSON
        Parámetros opcionales:
        - start_date: YYYY-MM-DD
        - end_date: YYYY-MM-DD
        - product_id: ID del producto
        - fumigation_id: ID de la fumigación
        - product_type: tipo de producto
        """
        queryset, error = self.get_filtered_queryset(request)
        if error:
            return Response(error, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ConsumeHistoryReportSerializer(queryset, many=True)
        
        # Calcular estadísticas
        total_cost = sum([item['total_cost'] for item in serializer.data])
        total_products_used = sum([float(item['used_stock']) for item in serializer.data])
        
        report_data = {
            'report_generated_at': timezone.now(),
            'total_consumption_records': queryset.count(),
            'total_products_used': total_products_used,
            'total_cost': total_cost,
            'filters_applied': {
                'start_date': request.query_params.get('start_date'),
                'end_date': request.query_params.get('end_date'),
                'product_id': request.query_params.get('product_id'),
                'fumigation_id': request.query_params.get('fumigation_id'),
                'product_type': request.query_params.get('product_type'),
            },
            'consumption_history': serializer.data
        }
        
        return Response(report_data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='reports/pdf')
    def consume_history_reports_pdf(self, request):
        """
        Endpoint: GET /history/reports/pdf/
        Genera reportes de historial de consumo en formato PDF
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
        title = Paragraph("Reporte de Historial de Consumo", title_style)
        elements.append(title)
        
        # Calcular estadísticas
        total_cost = sum([float(item.used_stock) * item.product.price for item in queryset if item.product.price])
        total_products_used = sum([float(item.used_stock) for item in queryset])
        
        # Información del reporte
        report_info = f"""
        <para>
        <b>Fecha de generación:</b> {timezone.now().strftime('%d/%m/%Y %H:%M')}<br/>
        <b>Total de registros:</b> {queryset.count()}<br/>
        <b>Total productos utilizados:</b> {total_products_used:.2f}<br/>
        <b>Costo total:</b> Q{total_cost:.2f}<br/>
        </para>
        """
        elements.append(Paragraph(report_info, styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Preparar datos para la tabla
        data = [['ID', 'Producto', 'Tipo', 'Cantidad Usada', 'Precio Unit.', 'Costo Total', 'Fecha']]
        
        for consumption in queryset:
            cost = float(consumption.used_stock) * consumption.product.price if consumption.product.price else 0
            data.append([
                str(consumption.id),
                consumption.product.product_name,
                consumption.product.product_type.product_type_name,
                f"{consumption.used_stock}",
                f"${consumption.product.price:.2f}" if consumption.product.price else "$0.00",
                f"${cost:.2f}",
                consumption.insert_date.strftime('%d/%m/%Y'),
            ])
        
        # Crear tabla
        table = Table(data, colWidths=[0.7*inch, 1.2*inch, 1*inch, 1*inch, 1*inch, 1*inch, 1*inch])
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
        response['Content-Disposition'] = f'attachment; filename="reporte_consumo_{timezone.now().strftime("%Y%m%d_%H%M")}.pdf"'
        
        return response

    @action(detail=False, methods=['get'], url_path='reports/excel')
    def consume_history_reports_excel(self, request):
        """
        Endpoint: GET /history/reports/excel/
        Genera reportes de historial de consumo en formato Excel
        """
        queryset, error = self.get_filtered_queryset(request)
        if error:
            return Response(error, status=status.HTTP_400_BAD_REQUEST)
        
        # Crear workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Historial de Consumo"
        
        # Estilos
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        center_alignment = Alignment(horizontal="center", vertical="center")
        
        # Encabezados
        headers = [
            'ID', 'Producto', 'Tipo de Producto', 'Proveedor', 'Cantidad Usada', 
            'Stock Restante', 'Precio Unitario', 'Costo Total', 'Fecha Consumo',
            'ID Fumigación', 'Cliente', 'Dirección Fumigación', 'Fecha Fumigación'
        ]
        
        # Escribir encabezados
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_alignment
        
        # Escribir datos
        for row, consumption in enumerate(queryset, 2):
            cost = float(consumption.used_stock) * consumption.product.price if consumption.product.price else 0
            
            ws.cell(row=row, column=1, value=consumption.id)
            ws.cell(row=row, column=2, value=consumption.product.product_name)
            ws.cell(row=row, column=3, value=consumption.product.product_type.product_type_name)
            ws.cell(row=row, column=4, value=consumption.product.provider or 'N/A')
            ws.cell(row=row, column=5, value=float(consumption.used_stock))
            ws.cell(row=row, column=6, value=float(consumption.remaining_stock) if consumption.remaining_stock else 0)
            ws.cell(row=row, column=7, value=consumption.product.price if consumption.product.price else 0)
            ws.cell(row=row, column=8, value=cost)
            ws.cell(row=row, column=9, value=consumption.insert_date.strftime('%d/%m/%Y %H:%M'))
            
            # Información de fumigación (si existe)
            if consumption.fumigation:
                ws.cell(row=row, column=10, value=consumption.fumigation.id)
                ws.cell(row=row, column=11, value=f"{consumption.fumigation.client.first_name} {consumption.fumigation.client.last_name}")
                ws.cell(row=row, column=12, value=consumption.fumigation.address)
                ws.cell(row=row, column=13, value=consumption.fumigation.requested_date.strftime('%d/%m/%Y %H:%M'))
            else:
                ws.cell(row=row, column=10, value='N/A')
                ws.cell(row=row, column=11, value='N/A')
                ws.cell(row=row, column=12, value='N/A')
                ws.cell(row=row, column=13, value='N/A')
        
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
        response['Content-Disposition'] = f'attachment; filename="reporte_consumo_{timezone.now().strftime("%Y%m%d_%H%M")}.xlsx"'
        
        return response