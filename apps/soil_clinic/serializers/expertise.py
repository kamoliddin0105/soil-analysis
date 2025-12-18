from rest_framework import serializers

from apps.soil_clinic.models.application import Application
from apps.soil_clinic.models.soil_cut import SoilCut
from apps.soil_clinic.serializers.conclusion import ConclusionSoilSampleSerializer, MorphologicalBlankSerializer, \
    ApplicationPhotoSerializer


class ExpertiseSoilCutSerializer(serializers.ModelSerializer):
    """Tuproq kesmasi"""
    samples = ConclusionSoilSampleSerializer(many=True, read_only=True)
    morphological_blanks = MorphologicalBlankSerializer(many=True, read_only=True)

    class Meta:
        model = SoilCut
        fields = ['id', 'cut_number', 'name', 'samples', 'morphological_blanks']


class ExpertiseApplicationDetailSerializer(serializers.ModelSerializer):
    """Ekspertiza uchun ariza tafsilotlari"""
    region_name = serializers.CharField(source='user.region.name_uz', read_only=True)
    district_name = serializers.CharField(source='user.district.name_uz', read_only=True)
    applicant_name = serializers.SerializerMethodField()
    soil_cuts = ExpertiseSoilCutSerializer(many=True, read_only=True)
    photos = ApplicationPhotoSerializer(source='files', many=True, read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'application_number', 'status', 'created_at',
            # Ariza ma'lumotlari
            'cadastral_number', 'object_address', 'coordinates', 'soil_name',
            'total_area', 'construction_area', 'landscaping_area',
            'region_name', 'district_name', 'applicant_name',
            # Xulosa ma'lumotlari
            'calculated_layer_thickness', 'calculated_removable_area',
            # Tahlil natijalari
            'soil_cuts', 'photos',
            # Ekspertiza ma'lumotlari
            'expertize_approved_at', 'expertize_approved_by',
            'rejection_reason'
        ]

    def get_applicant_name(self, obj):
        if obj.legal_full_name:
            return obj.legal_full_name
        return obj.individual_full_name


class ExpertiseApproveSerializer(serializers.Serializer):
    """Arizani tasdiqlash"""
    pass  # Hech qanday qo'shimcha maydon talab qilinmaydi


class ExpertiseRejectSerializer(serializers.Serializer):
    """Arizani rad etish"""
    rejection_reason = serializers.CharField(
        required=True,
        allow_blank=False,
        error_messages={
            'required': 'Rad etish sababi majburiy',
            'blank': 'Rad etish sababi bo\'sh bo\'lishi mumkin emas'
        }
    )

    def validate_rejection_reason(self, value):
        """Sabab validatsiyasi"""
        if len(value.strip()) < 5:
            raise serializers.ValidationError(
                "Rad etish sababi kamida 10 ta belgidan iborat bo'lishi kerak"
            )
        return value.strip()
