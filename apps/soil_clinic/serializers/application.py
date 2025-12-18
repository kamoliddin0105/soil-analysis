from django.db import transaction
from rest_framework import serializers

from apps.soil_clinic.constans import ApplicationStatus
from apps.soil_clinic.models.application import Application
from apps.soil_clinic.models.application_files import MorphologicalBlank, ApplicationPhoto
from apps.soil_clinic.models.soil_cut import SoilSample, SoilCut

class SoilSampleSerializer(serializers.ModelSerializer):
    selected_layers = serializers.SerializerMethodField()

    class Meta:
        model = SoilSample
        fields = [
            'id', 'sample_number', 'layer_depth_0_10', 'layer_depth_10_30',
            'layer_depth_30_60', 'layer_depth_60_90', 'layer_depth_90_120',
            'selected_layers', 'humus_percent', 'physical_clay_percent',
            'physical_sand_percent', 'il_particle_percent', 'mechanical_composition_name',
            'phosphorus_p2o5', 'potassium_k2o', 'salinity_degree', 'salinity_type',
            'dry_residue_percent', 'cl_value', 'so4_value'
        ]

    def get_selected_layers(self, obj):
        return obj.get_selected_layers()


class MorphologicalBlankSerializer(serializers.ModelSerializer):
    file = serializers.FileField(required=False, allow_null=True)
    file_name = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = MorphologicalBlank
        fields = ['id', 'file', 'file_name']


class ApplicationPhotoSerializer(serializers.ModelSerializer):
    photo = serializers.ImageField(required=False, allow_null=True)
    file_name = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = ApplicationPhoto
        fields = ['id', 'photo', 'file_name']


class SoilCutSerializer(serializers.ModelSerializer):
    samples = SoilSampleSerializer(many=True, required=False)
    morphological_blanks = MorphologicalBlankSerializer(many=True, required=False)

    class Meta:
        model = SoilCut
        fields = ['id', 'cut_number', 'name', 'samples', 'morphological_blanks']


class ApplicationCreateUpdateSerializer(serializers.ModelSerializer):
    soil_cuts = SoilCutSerializer(many=True, required=False)
    photos = ApplicationPhotoSerializer(many=True, required=False, source='files')
    laboratory_id = serializers.UUIDField(required=False, allow_null=True)

    # Files - not required initially
    eco_expertise_file = serializers.FileField(required=False, allow_null=True)
    right_document_file = serializers.FileField(required=False, allow_null=True)
    area_map_file = serializers.FileField(required=False, allow_null=True)

    class Meta:
        model = Application
        fields = [
            'id', 'status', 'has_soil_samples', 'laboratory_id',
            # Individual fields
            'individual_full_name', 'individual_phone_number',
            'individual_email', 'individual_pinfl',
            # Legal fields
            'legal_full_name', 'legal_phone_number',
            'legal_email', 'legal_pinfl',
            # Object info
            'cadastral_number', 'object_address', 'coordinates', 'soil_name',
            # Eco expertise
            'eco_expertise_date', 'eco_expertise_number', 'eco_expertise_file',
            # Right document
            'right_document_date', 'right_document_number', 'right_document_file',
            # Areas
            'total_area', 'construction_area', 'landscaping_area', 'area_map_file',
            # Soil cuts and photos
            'soil_cuts', 'photos'
        ]
        read_only_fields = ['id', 'status']

    def validate(self, data):
        """Validation rules"""
        has_soil_samples = data.get('has_soil_samples', self.instance.has_soil_samples if self.instance else True)

        # If has_soil_samples=True, soil_cuts with blanks are required
        if has_soil_samples:
            soil_cuts = data.get('soil_cuts', [])
            if soil_cuts:
                for i, cut in enumerate(soil_cuts):
                    blanks = cut.get('morphological_blanks', [])
                    if not blanks:
                        raise serializers.ValidationError({
                            'soil_cuts': f"Tuproq kesmasi #{i+1} uchun morfologik blank majburiy"
                        })
                    # Check if blanks have files
                    for j, blank in enumerate(blanks):
                        if not blank.get('file'):
                            raise serializers.ValidationError({
                                'soil_cuts': f"Tuproq kesmasi #{i+1}, blank #{j+1} uchun fayl majburiy"
                            })

        return data

    @transaction.atomic
    def create(self, validated_data):
        soil_cuts_data = validated_data.pop('soil_cuts', [])
        photos_data = validated_data.pop('files', [])
        laboratory_id = validated_data.pop('laboratory_id', None)

        # Set user from request
        validated_data['user'] = self.context['request'].user
        validated_data['status'] = ApplicationStatus.DRAFT

        application = Application.objects.create(**validated_data)

        # Create soil cuts with samples and blanks
        for cut_data in soil_cuts_data:
            samples_data = cut_data.pop('samples', [])
            blanks_data = cut_data.pop('morphological_blanks', [])

            soil_cut = SoilCut.objects.create(application=application, **cut_data)

            # Create samples
            for sample_data in samples_data:
                SoilSample.objects.create(soil_cut=soil_cut, **sample_data)

            # Create morphological blanks
            for blank_data in blanks_data:
                if blank_data.get('file'):  # Only create if file exists
                    MorphologicalBlank.objects.create(soil_cut=soil_cut, **blank_data)

        # Create photos
        for photo_data in photos_data:
            if photo_data.get('photo'):  # Only create if photo exists
                ApplicationPhoto.objects.create(application=application, **photo_data)

        return application

    @transaction.atomic
    def update(self, instance, validated_data):
        soil_cuts_data = validated_data.pop('soil_cuts', None)
        photos_data = validated_data.pop('files', None)
        laboratory_id = validated_data.pop('laboratory_id', None)

        # Update main fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        # Update soil cuts if provided
        if soil_cuts_data is not None:
            # Delete existing cuts and create new ones
            instance.soil_cuts.all().delete()

            for cut_data in soil_cuts_data:
                samples_data = cut_data.pop('samples', [])
                blanks_data = cut_data.pop('morphological_blanks', [])

                soil_cut = SoilCut.objects.create(application=instance, **cut_data)

                for sample_data in samples_data:
                    SoilSample.objects.create(soil_cut=soil_cut, **sample_data)

                for blank_data in blanks_data:
                    if blank_data.get('file'):
                        MorphologicalBlank.objects.create(soil_cut=soil_cut, **blank_data)

        # Update photos if provided
        if photos_data is not None:
            instance.files.all().delete()
            for photo_data in photos_data:
                if photo_data.get('photo'):
                    ApplicationPhoto.objects.create(application=instance, **photo_data)

        return instance


class ApplicationListSerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='user.region.name_uz', read_only=True)
    district_name = serializers.CharField(source='user.district.name_uz', read_only=True)
    applicant_name = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            'id', 'application_number', 'cadastral_number',
            'total_area', 'region_name', 'district_name',
            'status', 'created_at', 'rejection_reason', 'applicant_name','has_soil_samples'
        ]

    def get_applicant_name(self, obj):
        if obj.legal_full_name:
            return obj.legal_full_name
        return obj.individual_full_name