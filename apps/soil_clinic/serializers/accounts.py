from rest_framework import serializers

from apps.soil_clinic.models.application import Application
from apps.soil_clinic.models.application_files import MorphologicalBlank, ApplicationPhoto


class AccountingMorphologicalBlankSerializer(serializers.ModelSerializer):
    class Meta:
        model = MorphologicalBlank
        fields = ['id', 'file', 'file_name']


class AccountingApplicationPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationPhoto
        fields = ['id', 'photo', 'file_name']


class AccountingApplicationDetailSerializer(serializers.ModelSerializer):
    """Bug'alteriya uchun ariza tafsilotlari"""
    region_name = serializers.CharField(source='user.region.name_uz', read_only=True)
    district_name = serializers.CharField(source='user.district.name_uz', read_only=True)
    morphological_blanks = serializers.SerializerMethodField()
    photos = AccountingApplicationPhotoSerializer(many=True, read_only=True, source='files')

    class Meta:
        model = Application
        fields = [
            'id', 'application_number', 'status', 'created_at', 'has_soil_samples',
            # Applicant info
            'individual_full_name', 'individual_phone_number',
            'individual_email', 'individual_pinfl',
            'legal_full_name', 'legal_phone_number',
            'legal_email', 'legal_pinfl',
            # Object info
            'cadastral_number', 'object_address', 'coordinates', 'soil_name',
            'region_name', 'district_name', 'total_area',
            # Documents
            'eco_expertise_date', 'eco_expertise_number', 'eco_expertise_file',
            'right_document_date', 'right_document_number', 'right_document_file',
            'construction_area', 'landscaping_area', 'area_map_file',
            # Accounting files
            'contract_file', 'payment_receipt_file',
            # Photos and blanks
            'morphological_blanks', 'photos',
            # Rejection
            'rejection_reason'
        ]

    def get_morphological_blanks(self, obj):
        """Barcha tuproq kesmalaridagi morfologik blanklarni olish"""
        blanks = MorphologicalBlank.objects.filter(soil_cut__application=obj)
        return AccountingMorphologicalBlankSerializer(blanks, many=True).data


class AccountingUploadFilesSerializer(serializers.ModelSerializer):
    """Shartnoma va to'lov kvitansiyasi yuklash"""
    contract_file = serializers.FileField(required=True)
    payment_receipt_file = serializers.FileField(required=True)

    class Meta:
        model = Application
        fields = ['contract_file', 'payment_receipt_file']

    def validate(self, data):
        if not data.get('contract_file'):
            raise serializers.ValidationError({'contract_file': 'Shartnoma fayli majburiy'})
        if not data.get('payment_receipt_file'):
            raise serializers.ValidationError({'payment_receipt_file': "To'lov kvitansiyasi majburiy"})
        return data


class AccountingRejectSerializer(serializers.Serializer):
    """Rad etish uchun serializer"""
    REJECT_TYPES = (
        ('return_to_draft', 'Ortga qaytarish'),
        ('reject', 'Rad etish'),
    )

    reject_type = serializers.ChoiceField(choices=REJECT_TYPES, required=True)
    rejection_reason = serializers.CharField(required=True, allow_blank=False)

    def validate_rejection_reason(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Izoh yozish majburiy")
        return value.strip()
