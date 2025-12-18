import uuid

from django.conf import settings
from django.db import models
from django.db.models import FileField

from apps.soil_clinic.constans import ApplicationStatus, application_file_path
from apps.soil_clinic.utils import generate_application_number
from config.models import BaseModel


class Application(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=ApplicationStatus.choices, default=ApplicationStatus.DRAFT)
    application_number = models.CharField(max_length=100, unique=True, blank=True)
    has_soil_samples = models.BooleanField(default=True)
    rejection_reason = models.TextField(null=True)

    individual_full_name = models.CharField(max_length=255, null=True, blank=True)
    individual_phone_number = models.CharField(max_length=20, null=True, blank=True)
    individual_email = models.EmailField(max_length=254, null=True, blank=True)
    individual_pinfl = models.CharField(max_length=14, null=True, blank=True)

    legal_full_name = models.CharField(max_length=255, null=True, blank=True)
    legal_phone_number = models.CharField(max_length=20, null=True, blank=True)
    legal_email = models.EmailField(max_length=254, null=True, blank=True)
    legal_pinfl = models.CharField(max_length=14, null=True, blank=True)

    cadastral_number = models.CharField(max_length=255)
    object_address = models.TextField()
    coordinates = models.CharField(max_length=255)
    soil_name = models.CharField(max_length=255)

    eco_expertise_date = models.DateField()
    eco_expertise_number = models.CharField(max_length=255, null=True, blank=True)
    eco_expertise_file = models.FileField(upload_to=application_file_path)

    right_document_date = models.DateField()
    right_document_number = models.CharField(max_length=255, null=True, blank=True)
    right_document_file = models.FileField(upload_to=application_file_path)

    total_area = models.DecimalField(max_digits=12, decimal_places=2)
    construction_area = models.DecimalField(max_digits=12, decimal_places=2)
    landscaping_area = models.DecimalField(max_digits=12, decimal_places=2)
    area_map_file = models.FileField(upload_to=application_file_path)

    contract_file = models.FileField(upload_to=application_file_path, null=True, blank=True)
    payment_receipt_file = models.FileField(upload_to=application_file_path, null=True, blank=True)
    accounting_approved_at = models.DateTimeField(null=True, blank=True)
    accounting_approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                               blank=True,
                                               related_name='applications_accounting')

    calculated_layer_thickness = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    calculated_removable_area = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    conclusion_submitted_at = models.DateTimeField(null=True, blank=True)
    conclusion_submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                                blank=True,
                                                related_name='applications_conclusion')

    final_conclusion_file = FileField(upload_to=application_file_path, null=True, blank=True)
    expertize_approved_at = models.DateTimeField(null=True, blank=True)
    expertize_approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                              blank=True,
                                              related_name='applications_expertize')

    submitted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'applications'

    def save(self, *args, **kwargs):
        if not self.application_number:
            self.application_number = generate_application_number()
        super().save(*args, **kwargs)
