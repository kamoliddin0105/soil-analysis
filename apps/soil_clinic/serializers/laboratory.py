from rest_framework import serializers

from apps.soil_clinic.models.application import Application
from apps.soil_clinic.models.soil_cut import SoilCut, SoilSample


class LaboratorySoilSampleSerializer(serializers.ModelSerializer):
    """Tuproq namunasi - qatlam ma'lumotlari"""
    selected_layers = serializers.SerializerMethodField()
    is_taken = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    class Meta:
        model = SoilSample
        fields = [
            'id', 'sample_number',
            # Qatlam chuqurliklari
            'layer_depth_0_10', 'layer_depth_10_30', 'layer_depth_30_60',
            'layer_depth_60_90', 'layer_depth_90_120',
            'selected_layers', 'is_taken', 'status',
            # Tahlil natijalari
            'humus_percent', 'physical_clay_percent', 'physical_sand_percent',
            'il_particle_percent', 'mechanical_composition_name',
            'phosphorus_p2o5', 'potassium_k2o',
            'salinity_degree', 'salinity_type', 'dry_residue_percent',
            'cl_value', 'so4_value'
        ]

    def get_selected_layers(self, obj):
        """Tanlangan qatlamlar ro'yxati"""
        return obj.get_selected_layers()

    def get_is_taken(self, obj):
        """Namuna olinganmi yoki yo'qmi"""
        return any([
            obj.layer_depth_0_10, obj.layer_depth_10_30,
            obj.layer_depth_30_60, obj.layer_depth_60_90,
            obj.layer_depth_90_120
        ])

    def get_status(self, obj):
        """Har bir qatlam uchun status"""
        layers_status = {}

        # Check if analysis data is filled (once per sample)
        required_fields = [
            'humus_percent', 'physical_clay_percent', 'physical_sand_percent',
            'il_particle_percent', 'mechanical_composition_name',
            'phosphorus_p2o5', 'potassium_k2o',
            'salinity_degree', 'salinity_type', 'dry_residue_percent',
            'cl_value', 'so4_value'
        ]

        all_filled = all(getattr(obj, field) is not None for field in required_fields)

        # Check each layer
        layer_fields = {
            '0-10': 'layer_depth_0_10',
            '10-30': 'layer_depth_10_30',
            '30-60': 'layer_depth_30_60',
            '60-90': 'layer_depth_60_90',
            '90-120': 'layer_depth_90_120'
        }

        for layer_name, field_name in layer_fields.items():
            if getattr(obj, field_name):
                # If layer is selected AND analysis is complete
                layers_status[layer_name] = 'olingan' if all_filled else 'olinmagan'
            else:
                layers_status[layer_name] = 'olinmagan'

        return layers_status




class LaboratorySoilSampleUpdateSerializer(serializers.ModelSerializer):
    """Namuna tahlil natijalarini yangilash"""

    class Meta:
        model = SoilSample
        fields = [
            'humus_percent', 'physical_clay_percent', 'physical_sand_percent',
            'il_particle_percent', 'mechanical_composition_name',
            'phosphorus_p2o5', 'potassium_k2o',
            'salinity_degree', 'salinity_type', 'dry_residue_percent',
            'cl_value', 'so4_value'
        ]

    def validate(self, data):
        """Validate that all fields are provided together"""
        sample = self.instance

        # Check if sample layer is taken
        is_taken = any([
            sample.layer_depth_0_10, sample.layer_depth_10_30,
            sample.layer_depth_30_60, sample.layer_depth_60_90,
            sample.layer_depth_90_120
        ])

        if not is_taken:
            raise serializers.ValidationError("Bu namuna uchun qatlam tanlanmagan")

        # If updating, all fields should be provided
        required_fields = [
            'humus_percent', 'physical_clay_percent', 'physical_sand_percent',
            'il_particle_percent', 'mechanical_composition_name',
            'phosphorus_p2o5', 'potassium_k2o',
            'salinity_degree', 'salinity_type', 'dry_residue_percent',
            'cl_value', 'so4_value'
        ]

        field_labels = {
            'humus_percent': 'Gumus (%)',
            'physical_clay_percent': 'Fizik loy (%)',
            'physical_sand_percent': 'Fizik qum (%)',
            'il_particle_percent': 'IL zarracha (%)',
            'mechanical_composition_name': 'Mexanik tarkib nomi',
            'phosphorus_p2o5': 'Fosfor (P2O5)',
            'potassium_k2o': 'Kaliy (K2O)',
            'salinity_degree': "Sho'rlanish darajasi",
            'salinity_type': "Sho'rlanish tipi",
            'dry_residue_percent': 'Quruq qoldiq (%)',
            'cl_value': 'Cl qiymati',
            'so4_value': 'SO4 qiymati'
        }

        errors = {}
        for field in required_fields:
            if field not in data or data[field] is None:
                errors[field] = f"{field_labels[field]} majburiy"

        if errors:
            raise serializers.ValidationError(errors)

        return data


class LaboratorySoilCutSerializer(serializers.ModelSerializer):
    """Tuproq kesmasi va uning namunalari"""
    samples = LaboratorySoilSampleSerializer(many=True, read_only=True)

    class Meta:
        model = SoilCut
        fields = ['id', 'cut_number', 'name', 'samples']


class LaboratoryApplicationDetailSerializer(serializers.ModelSerializer):
    """Laboratoriya uchun ariza tafsilotlari"""
    region_name = serializers.CharField(source='user.region.name_uz', read_only=True)
    district_name = serializers.CharField(source='user.district.name_uz', read_only=True)
    applicant_name = serializers.SerializerMethodField()
    soil_cuts = LaboratorySoilCutSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'application_number', 'status', 'created_at',
            # Object info
            'cadastral_number', 'object_address', 'total_area',
            'region_name', 'district_name', 'applicant_name',
            # Soil cuts and samples
            'soil_cuts'
        ]

    def get_applicant_name(self, obj):
        if obj.legal_full_name:
            return obj.legal_full_name
        return obj.individual_full_name