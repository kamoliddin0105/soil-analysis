import uuid

from django.db import models

from apps.soil_clinic.constans import morphological_blank_path, application_photo_path
from config.models import BaseModel


class MorphologicalBlank(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    soil_cut = models.ForeignKey('SoilCut', on_delete=models.CASCADE, related_name='morphological_blanks')
    file = models.FileField(upload_to=morphological_blank_path)
    file_name = models.CharField(max_length=255)

    class Meta:
        db_table = 'morphological_blanks'

    def save(self, *args, **kwargs):
        if not self.file_name and self.file:
            self.file_name = self.file.name
        super().save(*args, **kwargs)

class ApplicationPhoto(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey('Application', on_delete=models.CASCADE, related_name='files')
    photo = models.ImageField(upload_to=application_photo_path)
    file_name = models.CharField(max_length=255)

    class Meta:
        db_table = 'application_photos'

    def save(self, *args, **kwargs):
        if not self.file_name and self.photo:
            self.file_name = self.photo.name
        super().save(*args, **kwargs)
