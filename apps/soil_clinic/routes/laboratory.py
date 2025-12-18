from django.db import transaction
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.soil_clinic.constans import ApplicationStatus
from apps.soil_clinic.models.application import Application
from apps.soil_clinic.models.soil_cut import SoilSample
from apps.soil_clinic.permissions import HasLaboratoryPermission
from apps.soil_clinic.serializers.application import ApplicationListSerializer
from apps.soil_clinic.serializers.laboratory import LaboratoryApplicationDetailSerializer, \
    LaboratorySoilSampleUpdateSerializer, LaboratorySoilSampleSerializer


class LaboratoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Laboratoriya bo'limi uchun ViewSet"""
    permission_classes = [IsAuthenticated,HasLaboratoryPermission]

    def get_queryset(self):
        """Faqat IN_LABORATORY statusdagi arizalarni ko'rsatish"""
        return Application.objects.filter(
            status=ApplicationStatus.IN_LABORATORY
        ).select_related('user', 'user__region', 'user__district').prefetch_related(
            'soil_cuts__samples'
        ).order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'list':
            return ApplicationListSerializer
        return LaboratoryApplicationDetailSerializer

    @action(detail=True, methods=['patch'], url_path='samples/(?P<sample_id>[^/.]+)')
    @transaction.atomic
    def update_sample(self, request, pk=None, sample_id=None):
        """Tuproq namunasi tahlil natijalarini yangilash"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_LABORATORY:
            return Response(
                {'error': "Faqat 'Laboratoriyada' statusdagi arizalarni tahrirlash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get sample
        try:
            sample = SoilSample.objects.get(
                id=sample_id,
                soil_cut__application=application
            )
        except SoilSample.DoesNotExist:
            return Response(
                {'error': 'Namuna topilmadi'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = LaboratorySoilSampleUpdateSerializer(
            sample, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Return updated sample data
        response_serializer = LaboratorySoilSampleSerializer(sample)
        return Response({
            'message': 'Namuna muvaffaqiyatli yangilandi',
            'data': response_serializer.data
        })

    @action(detail=True, methods=['post'], url_path='submit-conclusion')
    @transaction.atomic
    def submit_conclusion(self, request, pk=None):
        """Tahlil natijalarini tasdiqlash va xulosaga yuborish"""
        application = self.get_object()

        if application.status != ApplicationStatus.IN_LABORATORY:
            return Response(
                {'error': "Faqat 'Laboratoriyada' statusdagi arizalarni tasdiqlash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate all taken samples have analysis results
        incomplete_samples = []

        for soil_cut in application.soil_cuts.all():
            for sample in soil_cut.samples.all():
                # Check if sample is taken (at least one layer selected)
                is_taken = any([
                    sample.layer_depth_0_10, sample.layer_depth_10_30,
                    sample.layer_depth_30_60, sample.layer_depth_60_90,
                    sample.layer_depth_90_120
                ])

                if is_taken:
                    # Check if all required fields are filled
                    required_fields = [
                        'humus_percent', 'physical_clay_percent', 'physical_sand_percent',
                        'il_particle_percent', 'mechanical_composition_name',
                        'phosphorus_p2o5', 'potassium_k2o',
                        'salinity_degree', 'salinity_type', 'dry_residue_percent',
                        'cl_value', 'so4_value'
                    ]

                    missing_fields = [
                        field for field in required_fields
                        if getattr(sample, field) is None
                    ]

                    if missing_fields:
                        incomplete_samples.append({
                            'soil_cut': soil_cut.name or f"Kesma #{soil_cut.cut_number}",
                            'sample_number': sample.sample_number,
                            'missing_fields': missing_fields
                        })

        if incomplete_samples:
            return Response(
                {
                    'error': 'Barcha olingan namunalar uchun tahlil natijalari to\'ldirilishi kerak',
                    'incomplete_samples': incomplete_samples
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update status
        application.status = ApplicationStatus.WAITING_CONCLUSION
        application.conclusion_submitted_at = timezone.now()
        application.conclusion_submitted_by = request.user
        application.save()

        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': "Tahlil natijalari muvaffaqiyatli tasdiqlandi va xulosa kutilmoqda",
            'data': list_serializer.data
        })