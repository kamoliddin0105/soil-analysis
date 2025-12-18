from django.urls import path

from apps.soil_clinic.routes.expertise import ExpertiseViewSet

urlpatterns = [
    path('expertise/', ExpertiseViewSet.as_view({'get': 'list'}),
         name='expertise-list'),
    path('expertise/<uuid:pk>/', ExpertiseViewSet.as_view({'get': 'retrieve'}),
         name='expertise-detail'),
    path('expertise/<uuid:pk>/approve/',
         ExpertiseViewSet.as_view({'post': 'approve_application'}),
         name='expertise-approve'),
    path('expertise/<uuid:pk>/reject/',
         ExpertiseViewSet.as_view({'post': 'reject_application'}),
         name='expertise-reject'),
    path('expertise/<uuid:pk>/download-pdf/',
         ExpertiseViewSet.as_view({'get': 'download_pdf'}),
         name='expertise-download-pdf'),
]
