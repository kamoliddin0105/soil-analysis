from django.urls import path

from apps.agro_soiles.routes.locations import LocationRegionListAPIView, LocationDistrictListAPIView

urlpatterns = [
    path('locations/regions/', LocationRegionListAPIView.as_view(), name='locations_regions'),
    path('locations/districts/<str:region_id>/', LocationDistrictListAPIView.as_view(), name='locations_districts')
]
