from django.db import models


class ApplicationStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Qoralama'
    IN_ACCOUNTING = 'IN_ACCOUNTING', 'Buxgalteriyada'
    IN_LABORATORY = 'IN_LABORATORY', 'Laboratoriyada'
    WAITING_CONCLUSION = 'WAITING_CONCLUSION', 'Xulosa kutilmoqda'
    IN_EXPERTISE = 'IN_EXPERTISE', 'Ekspertizada'
    COMPLETED = 'COMPLETED', 'Yakunlandi'
    REJECTED = 'REJECTED', 'Rad etildi'


def application_file_path(instance, filename):
    """Ariza fayllari uchun yo'l"""
    return f'applications/{instance.application_number}/{filename}'


def morphological_blank_path(instance, filename):
    """Morfologik blank uchun yo'l"""
    return f'applications/{instance.soil_cut.application.application_number}/blanks/{filename}'


def application_photo_path(instance, filename):
    """Ariza rasmlari uchun yo'l"""
    return f'applications/{instance.application.application_number}/photos/{filename}'
