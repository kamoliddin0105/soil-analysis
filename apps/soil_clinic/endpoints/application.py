from rest_framework.routers import DefaultRouter

from apps.soil_clinic.routes.application import ApplicationViewSet

router = DefaultRouter()
router.include_format_suffixes = False

router.register('applications', ApplicationViewSet, basename='application')

urlpatterns = router.urls
