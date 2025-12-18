from django.urls import path

from apps.soil_clinic.routes.conclusion import ConclusionViewSet

urlpatterns = [
    # Conclusion URLs
    path('conclusion/', ConclusionViewSet.as_view({'get': 'list'}),
         name='conclusion-list'),
    path('conclusion/<uuid:pk>/', ConclusionViewSet.as_view({'get': 'retrieve'}),
         name='conclusion-detail'),
    path('conclusion/<uuid:pk>/submit/',
         ConclusionViewSet.as_view({'post': 'submit_conclusion'}),
         name='conclusion-submit'),
]