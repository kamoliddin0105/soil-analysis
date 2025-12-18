import uuid

from django.db import models

from config.models import BaseModel


class SoilCut(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey('Application', on_delete=models.CASCADE, related_name='soil_cuts')
    cut_number = models.IntegerField()
    name = models.CharField(null=True, blank=True, max_length=255)

    class Meta:
        db_table = 'soil_cuts'
        ordering = ['cut_number']
        unique_together = [['application', 'cut_number']]


class SoilSample(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    soil_cut = models.ForeignKey(SoilCut, on_delete=models.CASCADE, related_name='samples')
    sample_number = models.IntegerField()

    layer_depth_0_10 = models.BooleanField(default=False)
    layer_depth_10_30 = models.BooleanField(default=False)
    layer_depth_30_60 = models.BooleanField(default=False)
    layer_depth_60_90 = models.BooleanField(default=False)
    layer_depth_90_120 = models.BooleanField(default=False)

    humus_percent = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    physical_clay_percent = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    physical_sand_percent = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    il_particle_percent = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    mechanical_composition_name = models.CharField(max_length=255, null=True, blank=True)

    phosphorus_p2o5 = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    potassium_k2o = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    salinity_degree = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    salinity_type = models.CharField(max_length=255, null=True, blank=True)

    dry_residue_percent = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    cl_value = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    so4_value = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ['sample_number']
        unique_together = [['soil_cut', 'sample_number']]

    def get_selected_layers(self):
        layers = []
        if self.layer_depth_0_10:
            layers.append('0-10')
        if self.layer_depth_10_30:
            layers.append('10-30')
        if self.layer_depth_30_60:
            layers.append('30-60')
        if self.layer_depth_60_90:
            layers.append('60-90')
        if self.layer_depth_90_120:
            layers.append('90-120')
        return layers

    @property
    def is_taken(self):
        return any([
            self.layer_depth_0_10,
            self.layer_depth_10_30,
            self.layer_depth_30_60,
            self.layer_depth_60_90,
            self.layer_depth_90_120
        ])


