from rest_framework import serializers

from apps.soil_clinic.models.application import Application
from apps.soil_clinic.models.application_files import MorphologicalBlank, ApplicationPhoto
from apps.soil_clinic.models.soil_cut import SoilSample, SoilCut


class ConclusionSoilSampleSerializer(serializers.ModelSerializer):
    """Namuna tahlil natijalari"""
    selected_layers = serializers.SerializerMethodField()

    class Meta:
        model = SoilSample
        fields = [
            'id', 'sample_number', 'selected_layers',
            # Tahlil natijalari
            'humus_percent', 'physical_clay_percent', 'physical_sand_percent',
            'il_particle_percent', 'mechanical_composition_name',
            'phosphorus_p2o5', 'potassium_k2o',
            'salinity_degree', 'salinity_type', 'dry_residue_percent',
            'cl_value', 'so4_value'
        ]

    def get_selected_layers(self, obj):
        """Tanlangan qatlamlar"""
        return obj.get_selected_layers()


class MorphologicalBlankSerializer(serializers.ModelSerializer):
    """Morfologik blank"""
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = MorphologicalBlank
        fields = ['id', 'file_name', 'file_url', 'created_at']

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None


class ApplicationPhotoSerializer(serializers.ModelSerializer):
    """Ariza rasmlari"""
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = ApplicationPhoto
        fields = ['id', 'file_name', 'photo_url', 'created_at']

    def get_photo_url(self, obj):
        if obj.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.photo.url)
            return obj.photo.url
        return None


class ConclusionSoilCutSerializer(serializers.ModelSerializer):
    """Tuproq kesmasi va uning namunalari"""
    samples = ConclusionSoilSampleSerializer(many=True, read_only=True)
    morphological_blanks = MorphologicalBlankSerializer(many=True, read_only=True)

    class Meta:
        model = SoilCut
        fields = ['id', 'cut_number', 'name', 'samples', 'morphological_blanks']


class ConclusionApplicationDetailSerializer(serializers.ModelSerializer):
    """Xulosa uchun ariza tafsilotlari"""
    region_name = serializers.CharField(source='user.region.name_uz', read_only=True)
    district_name = serializers.CharField(source='user.district.name_uz', read_only=True)
    applicant_name = serializers.SerializerMethodField()
    soil_cuts = ConclusionSoilCutSerializer(many=True, read_only=True)
    photos = ApplicationPhotoSerializer(source='files', many=True, read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'application_number', 'status', 'created_at',
            # Ariza ma'lumotlari
            'cadastral_number', 'object_address', 'coordinates', 'soil_name',
            'total_area', 'construction_area', 'landscaping_area',
            'region_name', 'district_name', 'applicant_name',
            # Tahlil natijalari
            'soil_cuts', 'photos',
            # Xulosa ma'lumotlari
            'calculated_layer_thickness', 'calculated_removable_area',
            'expertize_approved_at', 'expertize_approved_by', 'rejection_reason'
        ]

    def get_applicant_name(self, obj):
        if obj.legal_full_name:
            return obj.legal_full_name
        return obj.individual_full_name


class ConclusionSubmitSerializer(serializers.Serializer):
    """Xulosa tasdiqlash"""
    calculated_layer_thickness = serializers.DecimalField(
        max_digits=10, decimal_places=2,
        required=True,
        error_messages={
            'required': 'Hudud unumdor qatlam qalinligi majburiy',
            'invalid': 'Noto\'g\'ri format'
        }
    )
    calculated_removable_area = serializers.DecimalField(
        max_digits=12, decimal_places=2,
        required=True,
        error_messages={
            'required': 'Hudud sidirib olinadigan maydon majburiy',
            'invalid': 'Noto\'g\'ri format'
        }
    )

    def validate_calculated_layer_thickness(self, value):
        """Qatlam qalinligi validatsiyasi"""
        if value <= 0:
            raise serializers.ValidationError("Qatlam qalinligi 0 dan katta bo'lishi kerak")
        if value > 200:
            raise serializers.ValidationError("Qatlam qalinligi 200 sm dan oshmasligi kerak")
        return value

    def validate_calculated_removable_area(self, value):
        """Maydon validatsiyasi"""
        if value <= 0:
            raise serializers.ValidationError("Maydon 0 dan katta bo'lishi kerak")
        return value
