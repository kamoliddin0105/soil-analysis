from django.db import transaction
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.soil_clinic.constans import ApplicationStatus
from apps.soil_clinic.models.application import Application
from apps.soil_clinic.permissions import HasConclusionPermission
from apps.soil_clinic.serializers.application import ApplicationListSerializer
from apps.soil_clinic.serializers.conclusion import ConclusionApplicationDetailSerializer, ConclusionSubmitSerializer


class ConclusionViewSet(viewsets.ReadOnlyModelViewSet):
    """Xulosa bo'limi uchun ViewSet"""
    permission_classes = [IsAuthenticated,HasConclusionPermission]
    serializer_class = ConclusionApplicationDetailSerializer

    def get_queryset(self):
        """Faqat WAITING_CONCLUSION statusdagi arizalarni ko'rsatish"""
        return Application.objects.filter(
            status=ApplicationStatus.WAITING_CONCLUSION
        ).select_related(
            'user', 'user__region', 'user__district'
        ).prefetch_related(
            'soil_cuts__samples',
            'soil_cuts__morphological_blanks',
            'files'
        ).order_by('-conclusion_submitted_at')

    @action(detail=True, methods=['post'], url_path='submit')
    @transaction.atomic
    def submit_conclusion(self, request, pk=None):
        """Xulosa kiritish va ekspertizaga yuborish"""
        application = self.get_object()

        if application.status != ApplicationStatus.WAITING_CONCLUSION:
            return Response(
                {'error': "Faqat 'Xulosa kutilmoqda' statusdagi arizalarni tasdiqlash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate input data
        serializer = ConclusionSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Update application
        application.calculated_layer_thickness = serializer.validated_data['calculated_layer_thickness']
        application.calculated_removable_area = serializer.validated_data['calculated_removable_area']
        application.status = ApplicationStatus.IN_EXPERTISE
        application.expertize_approved_at = timezone.now()
        application.expertize_approved_by = request.user
        application.save()

        # Return updated data
        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': "Xulosa muvaffaqiyatli tasdiqlandi va ekspertizaga yuborildi",
            'data': list_serializer.data
        })