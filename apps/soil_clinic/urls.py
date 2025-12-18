from apps.soil_clinic.endpoints.accounts import urlpatterns as accounts_urlpatterns
from apps.soil_clinic.endpoints.application import urlpatterns as applications_urlpatterns
from apps.soil_clinic.endpoints.laboratory import urlpatterns as laboratory_urlpatterns
from apps.soil_clinic.endpoints.conclusion import urlpatterns as conclusion_urlpatterns
from apps.soil_clinic.endpoints.expertise import urlpatterns as expertise_urlpatterns

app_name = 'soil_clinic'

urlpatterns = []

urlpatterns += accounts_urlpatterns
urlpatterns += applications_urlpatterns
urlpatterns += laboratory_urlpatterns
urlpatterns += conclusion_urlpatterns
urlpatterns += expertise_urlpatterns
