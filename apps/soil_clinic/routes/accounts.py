from django.db import transaction
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.soil_clinic.constans import ApplicationStatus
from apps.soil_clinic.models.application import Application
from apps.soil_clinic.permissions import HasAccountingPermission
from apps.soil_clinic.serializers.accounts import  AccountingUploadFilesSerializer, \
    AccountingRejectSerializer, AccountingApplicationDetailSerializer
from apps.soil_clinic.serializers.application import ApplicationListSerializer


class AccountingViewSet(viewsets.ReadOnlyModelViewSet):
    """Bug'alteriya bo'limi uchun ViewSet"""
    permission_classes = [IsAuthenticated,HasAccountingPermission]

    def get_queryset(self):
        """Faqat IN_ACCOUNTING statusdagi arizalarni ko'rsatish"""
        return Application.objects.filter(
            status=ApplicationStatus.IN_ACCOUNTING
        ).select_related('user', 'user__region', 'user__district').order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'list':
            return ApplicationListSerializer
        elif self.action == 'upload_files':
            return AccountingUploadFilesSerializer
        elif self.action == 'reject':
            return AccountingRejectSerializer
        return AccountingApplicationDetailSerializer

    @action(detail=True, methods=['patch'], url_path='upload-files')
    @transaction.atomic
    def upload_files(self, request, pk=None):
        """Shartnoma va to'lov kvitansiyasi yuklash"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_ACCOUNTING:
            return Response(
                {'error': "Faqat 'Buxgalteriyada' statusdagi arizalarga fayl yuklash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(application, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Return detail format
        detail_serializer = AccountingApplicationDetailSerializer(application)
        return Response({
            'message': "Fayllar muvaffaqiyatli yuklandi",
            'data': detail_serializer.data
        })

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def approve(self, request, pk=None):
        """Arizani tasdiqlash va keyingi bosqichga yuborish"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_ACCOUNTING:
            return Response(
                {'error': "Faqat 'Buxgalteriyada' statusdagi arizalarni tasdiqlash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if contract and payment files are uploaded
        if not application.contract_file or not application.payment_receipt_file:
            return Response(
                {'error': "Shartnoma va to'lov kvitansiyasi yuklanishi kerak"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Set accounting approval data
        application.accounting_approved_at = timezone.now()
        application.accounting_approved_by = request.user

        # Agar tuproq namunalari bo'lmasa, to'g'ridan-to'g'ri xulosaga yuborish
        if not application.has_soil_samples:
            application.status = ApplicationStatus.WAITING_CONCLUSION
            application.conclusion_submitted_at = timezone.now()
            application.conclusion_submitted_by = request.user
            message = "Ariza muvaffaqiyatli tasdiqlandi va xulosaga yuborildi (tuproq namunalari yo'q)"
        else:
            # Agar tuproq namunalari bo'lsa, laboratoriyaga yuborish
            application.status = ApplicationStatus.IN_LABORATORY
            message = "Ariza muvaffaqiyatli tasdiqlandi va laboratoriyaga yuborildi"

        application.save()

        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': message,
            'data': list_serializer.data
        })

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def reject(self, request, pk=None):
        """Arizani rad etish yoki ortga qaytarish"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_ACCOUNTING:
            return Response(
                {'error': "Faqat 'Buxgalteriyada' statusdagi arizalarni rad etish mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reject_type = serializer.validated_data['reject_type']
        rejection_reason = serializer.validated_data['rejection_reason']

        application.rejection_reason = rejection_reason

        if reject_type == 'return_to_draft':
            # Ortga qaytarish - Draft'ga
            application.status = ApplicationStatus.DRAFT
            message = "Ariza tuzatish uchun ortga qaytarildi"
        else:
            # Rad etish - Rejected'ga
            application.status = ApplicationStatus.REJECTED
            message = "Ariza rad etildi"

        application.save()

        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': message,
            'data': list_serializer.data
        })
