from apps.agro_soiles.endpoints.locations import urlpatterns as location_urls
from apps.agro_soiles.endpoints.users import urlpatterns as user_urls

app_name = "agro_soiles"
urlpatterns = []

urlpatterns += location_urls
urlpatterns += user_urls