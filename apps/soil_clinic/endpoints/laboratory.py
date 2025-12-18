from django.urls import path

from apps.soil_clinic.routes.laboratory import LaboratoryViewSet

urlpatterns = [
    # Laboratory URLs
    path('laboratory/', LaboratoryViewSet.as_view({'get': 'list'}),
         name='laboratory-list'),
    path('laboratory/<uuid:pk>/', LaboratoryViewSet.as_view({'get': 'retrieve'}),
         name='laboratory-detail'),
    path('laboratory/<uuid:pk>/samples/<uuid:sample_id>/',
         LaboratoryViewSet.as_view({'patch': 'update_sample'}),
         name='laboratory-update-sample'),
    path('laboratory/<uuid:pk>/submit-conclusion/',
         LaboratoryViewSet.as_view({'post': 'submit_conclusion'}),
         name='laboratory-submit-conclusion'),
]
