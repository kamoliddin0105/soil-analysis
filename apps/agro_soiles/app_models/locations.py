import uuid

from django.db import models

from config.models import BaseModel


class Region(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.IntegerField(unique=True)

    name_uz = models.CharField(max_length=155, null=True, blank=True)
    name_cyr = models.CharField(max_length=155, null=True, blank=True)

    class Meta:
        db_table = 'regions'


class District(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.IntegerField(unique=True)

    name_uz = models.CharField(max_length=155, null=True, blank=True)
    name_cyr = models.CharField(max_length=155, null=True, blank=True)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='districts')

    class Meta:
        db_table = 'districts'