import json

from django.db import transaction
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.soil_clinic.constans import ApplicationStatus
from apps.soil_clinic.models.application import Application
from apps.soil_clinic.permissions import HasRegionalPermission
from apps.soil_clinic.serializers.application import ApplicationListSerializer, ApplicationCreateUpdateSerializer


class ApplicationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated,HasRegionalPermission]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer(self, *args, **kwargs):
        """Override to handle JSON strings in multipart data"""
        if self.request.method in ['POST', 'PUT', 'PATCH'] and hasattr(self.request, 'data'):
            # Create a mutable dict from request data
            data = {}

            # Copy all non-file fields
            for key, value in self.request.data.items():
                if key not in ['soil_cuts', 'photos']:
                    data[key] = value

            # Parse soil_cuts if it's a JSON string
            if 'soil_cuts' in self.request.data:
                soil_cuts_str = self.request.data.get('soil_cuts')
                if isinstance(soil_cuts_str, str):
                    try:
                        soil_cuts = json.loads(soil_cuts_str)

                        # Attach morphological blank files
                        for i, cut in enumerate(soil_cuts):
                            if 'morphological_blanks' in cut:
                                for j, blank in enumerate(cut['morphological_blanks']):
                                    file_key = f'soil_cuts[{i}][morphological_blanks][{j}][file]'
                                    if file_key in self.request.FILES:
                                        blank['file'] = self.request.FILES[file_key]

                        data['soil_cuts'] = soil_cuts
                    except (json.JSONDecodeError, TypeError):
                        data['soil_cuts'] = []

            # Parse photos if it's a JSON string
            if 'photos' in self.request.data:
                photos_str = self.request.data.get('photos')
                if isinstance(photos_str, str):
                    try:
                        photos = json.loads(photos_str)

                        # Attach photo files
                        for i, photo in enumerate(photos):
                            photo_key = f'photos[{i}][photo]'
                            if photo_key in self.request.FILES:
                                photo['photo'] = self.request.FILES[photo_key]

                        data['photos'] = photos
                    except (json.JSONDecodeError, TypeError):
                        data['photos'] = []

            kwargs['data'] = data

        return super().get_serializer(*args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        queryset = Application.objects.filter(user=user)

        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Filter by region (if user has region)
        if hasattr(user, 'region') and user.region:
            queryset = queryset.filter(user__region=user.region)

        return queryset.select_related('user', 'user__region', 'user__district').order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'list':
            return ApplicationListSerializer
        return ApplicationCreateUpdateSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        # Return list format after creation
        list_serializer = ApplicationListSerializer(serializer.instance)
        headers = self.get_success_headers(serializer.data)
        return Response(
            list_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()

        # Check if user can edit - only IN_ACCOUNTING status
        if instance.status != ApplicationStatus.IN_ACCOUNTING:
            return Response(
                {'error': "Faqat 'Buxgalteriyada' statusidagi arizalarni o'zgartirish mumkin"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # Return list format
        list_serializer = ApplicationListSerializer(serializer.instance)
        return Response(list_serializer.data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def submit(self, request, pk=None):
        """Submit application (Tasdiqlash)"""
        application = self.get_object()

        if application.status != ApplicationStatus.DRAFT:
            return Response(
                {'error': "Faqat 'Qoralama' statusidagi arizalarni tasdiqlash mumkin"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate all required fields are filled
        required_fields = [
            'cadastral_number', 'object_address', 'coordinates', 'soil_name',
            'eco_expertise_date', 'eco_expertise_file',
            'right_document_date', 'right_document_file',
            'total_area', 'construction_area', 'landscaping_area', 'area_map_file'
        ]

        missing_fields = []
        for field in required_fields:
            if not getattr(application, field):
                missing_fields.append(field)

        if missing_fields:
            return Response(
                {'error': 'Barcha majburiy maydonlarni to\'ldiring', 'missing_fields': missing_fields},
                status=status.HTTP_400_BAD_REQUEST
            )

        # If has_soil_samples, check soil_cuts and blanks
        if application.has_soil_samples:
            if not application.soil_cuts.exists():
                return Response(
                    {'error': 'Tuproq namunalari mavjud bo\'lsa, kamida bitta tuproq kesmasi qo\'shilishi kerak'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check each soil_cut has morphological blanks
            for soil_cut in application.soil_cuts.all():
                if not soil_cut.morphological_blanks.exists():
                    return Response(
                        {
                            'error': f'Tuproq kesmasi "{soil_cut.name or soil_cut.cut_number}" uchun morfologik blank yuklanishi kerak'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

        application.status = ApplicationStatus.IN_ACCOUNTING
        application.submitted_at = timezone.now()
        application.save()

        list_serializer = ApplicationListSerializer(application)
        return Response({
            'message': "Ariza muvaffaqiyatli buxgalteriyaga yuborildi",
            'data': list_serializer.data
        })

