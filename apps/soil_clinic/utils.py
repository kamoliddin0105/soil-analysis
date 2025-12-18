import os
from datetime import datetime
from io import BytesIO

from django.conf import settings
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from rest_framework.exceptions import ValidationError

from apps.soil_clinic.constans import ApplicationStatus


def generate_application_number():
    from apps.soil_clinic.models.application import Application
    today = timezone.now()
    month = today.strftime("%m")
    year = int(today.year % 100)
    prefix = f"{month}{year}"

    last_application = (Application.objects.filter(application_number__startswith=prefix)
                        .order_by('-application_number').first())

    if last_application:
        last_number = int(last_application.application_number.split('-')[-1])
        new_number = last_number + 1
    else:
        new_number = 1

    return f"{prefix}-{new_number:03d}"


def validate_file_size(file, max_size=10 * 1024 * 1024):
    if file.size > max_size:
        raise ValidationError(f'Fayl hajmi {max_size / (1024 * 1024)} MB dan oshmasligi kerak.')


def validate_file_extension(file, allowed_extensions):
    ext = os.path.splitext(file.name)[1][1:].lower()
    if ext not in allowed_extensions:
        raise ValidationError(
            f'Faqat quyidagi formatlar qabul qilinadi: {", ".join(allowed_extensions)}'
        )


def validate_image_file(file):
    validate_file_size(file)
    validate_file_extension(file, ['jpg', 'jpeg', 'png'])


def validate_pdf_file(file):
    validate_file_size(file)
    validate_file_extension(file, ['pdf'])


def can_edit_application(application, user):
    if application.status != ApplicationStatus.DRAFT:
        return False

    if application.created_by != user:
        return False

    return True


def can_delete_application(application, user):
    return can_edit_application(application, user)


def get_user_regions(user):
    if user.is_superuser:
        return None  # Barcha viloyatlar

    if hasattr(user, 'region') and user.region:
        return [user.region]

    return []


def get_user_districts(user):
    if user.is_superuser:
        return None

    if hasattr(user, 'district') and user.district:
        return [user.district]

    return []




def register_fonts():
    """Register fonts for Uzbek/Cyrillic support"""
    # ReportLab uchun font ro'yxatdan o'tkazish
    # Bu yerda Arial yoki DejaVu Sans kabi Unicode fontlarni ishlatishingiz kerak
    # Agar fontlar mavjud bo'lmasa, oddiy fontlardan foydalaniladi
    try:
        font_path = os.path.join(settings.BASE_DIR, 'static', 'fonts', 'DejaVuSans.ttf')
        font_bold_path = os.path.join(settings.BASE_DIR, 'static', 'fonts', 'DejaVuSans-Bold.ttf')

        if os.path.exists(font_path):
            pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))
        if os.path.exists(font_bold_path):
            pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', font_bold_path))
    except Exception as e:
        print(f"Font registration error: {e}")


def generate_conclusion_pdf(application):
    """
    Ariza uchun xulosa PDF generatsiya qilish
    """
    register_fonts()

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    # Story - PDF tarkibi
    story = []

    # Styles
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=12,
        fontName='DejaVuSans-Bold' if 'DejaVuSans-Bold' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold'
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=10,
        fontName='DejaVuSans-Bold' if 'DejaVuSans-Bold' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold'
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        fontName='DejaVuSans' if 'DejaVuSans' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
    )

    # Header - Tasdiqlash
    story.append(Paragraph('"TASDIQLAYMAN"', ParagraphStyle('Right', parent=normal_style, alignment=TA_RIGHT)))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        'Tuproqshunoslik va agrokimyoviy tadqiqotlar instituti<br/>("Tuproq klinikasi" IK, mintaqaviy bo\'linmalar)',
        ParagraphStyle('RightSmall', parent=normal_style, alignment=TA_RIGHT, fontSize=9)
    ))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        'rahbari ____________________________ (F.I.SH)',
        ParagraphStyle('RightSmall', parent=normal_style, alignment=TA_RIGHT, fontSize=9)
    ))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        f'"____" ________ {datetime.now().year} y.',
        ParagraphStyle('RightSmall', parent=normal_style, alignment=TA_RIGHT, fontSize=9)
    ))
    story.append(Spacer(1, 1 * cm))

    # Title
    story.append(Paragraph(
        f'TUPROQNING UNUMDOR QATLAMI TО''G''RISIDA<br/>XULOSA N {application.application_number}',
        title_style
    ))
    story.append(Spacer(1, 0.5 * cm))

    # Applicant info
    applicant_name = application.legal_full_name if application.legal_full_name else application.individual_full_name
    location = f"{application.user.region.name_uz}, {application.user.district.name_uz}, {application.object_address}"

    story.append(Paragraph(
        f'<u>{applicant_name} ga qarashli {location}</u>',
        ParagraphStyle('Underline', parent=normal_style, alignment=TA_CENTER)
    ))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        '<i>(Sub\'ekt nomi va ob\'ektni joylashuv manzili)</i>',
        ParagraphStyle('Italic', parent=normal_style, alignment=TA_CENTER, fontSize=8)
    ))
    story.append(Spacer(1, 0.8 * cm))

    # 1. Asoslar
    story.append(
        Paragraph('1. Tuproq tadqiqot ishlarini o\'tkazish uchun asos va taqdim qilingan hujjatlar:', heading_style))
    story.append(Paragraph(
        f'1.1. Tuproqning unumdor qatlamini aniqlash yuzasidan sub\'ekt murojaati {application.submitted_at.strftime("%d.%m.%Y") if application.submitted_at else ""} (sanasi va raqami);',
        normal_style
    ))
    story.append(Paragraph(
        f'1.2. Tuproq tadqiqot ishlari o\'tkaziladigan hududning tegishlilik yuzasidan huquqiy hujjat nusxasi; '
        f'{application.right_document_number} {application.right_document_date.strftime("%d.%m.%Y")}',
        normal_style
    ))
    story.append(Paragraph(
        f'1.3. Yer uchastkasi chegarasi, umumiy maydoni, qurilish osti va obodonlashtiriladigan maydonlar to\'g\'risida 1:500 masshtabli (Google Earth) o\'lchamdagi xarita;',
        normal_style
    ))
    story.append(Paragraph(
        f'1.4. Ekologik ekspertiza xulosasi. {application.eco_expertise_number} {application.eco_expertise_date.strftime("%d.%m.%Y")}',
        normal_style
    ))
    story.append(Spacer(1, 0.5 * cm))

    # 2. Hududning tavsifi
    story.append(Paragraph('2. Hududning qisqacha tavsifi va tuproq-tadqiqot natijalari:', heading_style))
    story.append(Paragraph(
        f'2.1. Hududning geografik joylashuvi va tuproq nomi; {application.coordinates}, {application.soil_name}',
        normal_style
    ))
    story.append(Paragraph(
        f'2.2. Hududda o\'tkazilgan dala tadqiqot ishlari, tushirilgan tuproq kesmalari, tuproq genetik qatlamlari va morfologik belgilari, olingan tuproq na\'munalari; mavjud',
        normal_style
    ))
    story.append(Paragraph(
        f'2.3. Laboratoriya tahlil natijalari, tuproqning mexanik tarkibi, sho\'rlanishi, tuproq tarkibidagi gumus va harakatchan fosfor, almashinuvchan kaliy miqdori.',
        normal_style
    ))
    story.append(Spacer(1, 0.5 * cm))

    # Table header
    story.append(Paragraph('<b>Tuproq tadqiqot natijalari</b>', normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Create table data
    table_data = [
        ['Tuproq\nkesmasi\n№', 'Qatlam\nchuqurligi,\nsm', 'Fizik\nloy,\n%', 'Fizik\nqum,\n%',
         'Il\nzarracha,\n%', 'Nomi', 'Gumus,\n%', 'P₂O₅', 'K₂O',
         'Darajasi', 'Tipi', 'Quruq\nqoldiq,\n%', 'Cl', 'SO₄']
    ]

    # Add data from soil samples
    for soil_cut in application.soil_cuts.all():
        for sample in soil_cut.samples.all():
            if sample.is_taken:
                layers = sample.get_selected_layers()
                layer_text = ', '.join(layers) if layers else '-'

                table_data.append([
                    str(soil_cut.cut_number),
                    layer_text,
                    str(sample.physical_clay_percent or '-'),
                    str(sample.physical_sand_percent or '-'),
                    str(sample.il_particle_percent or '-'),
                    sample.mechanical_composition_name or '-',
                    str(sample.humus_percent or '-'),
                    str(sample.phosphorus_p2o5 or '-'),
                    str(sample.potassium_k2o or '-'),
                    str(sample.salinity_degree or '-'),
                    sample.salinity_type or '-',
                    str(sample.dry_residue_percent or '-'),
                    str(sample.cl_value or '-'),
                    str(sample.so4_value or '-')
                ])

    # Create table
    table = Table(table_data,
                  colWidths=[1.2 * cm, 1.5 * cm, 1 * cm, 1 * cm, 1 * cm, 2 * cm, 1 * cm, 1 * cm, 1 * cm, 1.5 * cm,
                             1.5 * cm, 1.2 * cm, 0.8 * cm, 0.8 * cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.8 * cm))

    # 3. Xulosa
    story.append(Paragraph('3. Tuproqning unumdor qatlami qalinligi va sidirib olinadigan maydon yuzasidan xulosa:',
                           heading_style))

    # Calculate volume
    volume = float(application.calculated_layer_thickness or 0) * float(
        application.calculated_removable_area or 0) / 100

    story.append(Paragraph(
        f'3.1. Hudud uchun hisoblab chiqilgan unumdor qatlam qalinligi va sidirib olinadigan maydon; '
        f'tuproq tahlil natijasi asosida {application.calculated_layer_thickness} sm qalinlikdagi unumdor qatlamdan, '
        f'qurilish osti {application.calculated_removable_area} kv.m maydondan jami {volume:.2f} m³ hajmda '
        f'tuproq sidirib olinishi shart.',
        normal_style
    ))
    story.append(Paragraph(
        f'3.2. Sidirib olinadigan tuproq qatlamining qishloq xo\'jaligida foydalanishga yaroqliligi yuzasidan hamda '
        f'tuproqning xossa va xususiyatlari bo\'yicha ko\'rsatkichlari nisbatan past bo\'lgan maydonlarga olib chiqilishi '
        f'yuzasidan xulosa beradi.',
        normal_style
    ))
    story.append(Paragraph(
        f'3.3. Tuproqning morfologik ko\'rsatkichlari, tuproq xaritasi va tuproq kesmasi tushirilgan fotoalbom ilova qilinadi.',
        normal_style
    ))
    story.append(Spacer(1, 1 * cm))

    # Signature
    story.append(Paragraph(
        f'Tuproqshunoslik mutaxassisi _________________ {application.expertize_approved_by.get_full_name() if application.expertize_approved_by else ""}',
        normal_style
    ))

    # Build PDF
    doc.build(story)
    buffer.seek(0)

    return buffer