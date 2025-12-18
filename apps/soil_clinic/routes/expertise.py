from django.core.files.base import ContentFile
from django.db import transaction
from django.http import FileResponse
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.soil_clinic.constans import ApplicationStatus
from apps.soil_clinic.models.application import Application
from apps.soil_clinic.permissions import HasExpertisePermission
from apps.soil_clinic.serializers.application import ApplicationListSerializer
from apps.soil_clinic.serializers.expertise import ExpertiseApplicationDetailSerializer, ExpertiseApproveSerializer, \
    ExpertiseRejectSerializer
from apps.soil_clinic.utils import generate_conclusion_pdf


class ExpertiseViewSet(viewsets.ReadOnlyModelViewSet):
    """Ekspertiza bo'limi uchun ViewSet"""
    permission_classes = [IsAuthenticated,HasExpertisePermission]
    serializer_class = ExpertiseApplicationDetailSerializer

    def get_queryset(self):
        """Faqat IN_EXPERTISE statusdagi arizalarni ko'rsatish"""
        return Application.objects.filter(
            status=ApplicationStatus.IN_EXPERTISE
        ).select_related(
            'user', 'user__region', 'user__district',
            'expertize_approved_by'
        ).prefetch_related(
            'soil_cuts__samples',
            'soil_cuts__morphological_blanks',
            'files'
        ).order_by('-expertize_approved_at')

    @action(detail=True, methods=['post'], url_path='approve')
    @transaction.atomic
    def approve_application(self, request, pk=None):
        """Arizani tasdiqlash va yakunlash"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_EXPERTISE:
            return Response(
                {'error': "Faqat 'Ekspertizada' statusdagi arizalarni tasdiqlash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate (hech qanday qo'shimcha ma'lumot talab qilinmaydi)
        serializer = ExpertiseApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Generate PDF conclusion
        try:
            pdf_buffer = generate_conclusion_pdf(application)
            pdf_filename = f"xulosa_{application.application_number}.pdf"

            # Save PDF to application
            application.final_conclusion_file.save(
                pdf_filename,
                ContentFile(pdf_buffer.read()),
                save=False
            )
        except Exception as e:
            return Response(
                {'error': f'PDF generatsiya qilishda xatolik: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Update status to COMPLETED
        application.status = ApplicationStatus.COMPLETED
        application.completed_at = timezone.now()
        application.rejection_reason = None  # Agar avval rad etilgan bo'lsa, tozalash
        application.save()

        # Return updated data
        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': "Ariza muvaffaqiyatli tasdiqlandi va yakunlandi",
            'data': list_serializer.data,
            'pdf_url': request.build_absolute_uri(
                application.final_conclusion_file.url) if application.final_conclusion_file else None
        })

    @action(detail=True, methods=['post'], url_path='reject')
    @transaction.atomic
    def reject_application(self, request, pk=None):
        """Arizani rad etish va xulosaga qaytarish"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_EXPERTISE:
            return Response(
                {'error': "Faqat 'Ekspertizada' statusdagi arizalarni rad etish mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate rejection reason
        serializer = ExpertiseRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Update status back to WAITING_CONCLUSION
        application.status = ApplicationStatus.WAITING_CONCLUSION
        application.rejection_reason = serializer.validated_data['rejection_reason']
        application.expertize_approved_at = None
        application.expertize_approved_by = None
        application.save()

        # Return updated data
        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': "Ariza rad etildi va xulosa bo'limiga qaytarildi",
            'data': list_serializer.data
        })

    @action(detail=True, methods=['get'], url_path='download-pdf')
    def download_pdf(self, request, pk=None):
        """Yakuniy xulosa PDF ni yuklab olish"""
        application = self.get_object()

        if not application.final_conclusion_file:
            return Response(
                {'error': 'PDF fayl topilmadi'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Return PDF file
        return FileResponse(
            application.final_conclusion_file.open('rb'),
            as_attachment=True,
            filename=f"xulosa_{application.application_number}.pdf"
        )