from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.agro_soiles.routes.users import UserModelViewSet, UsersRoleModelViewSet, UsersPermissionAPIView

router = DefaultRouter()
router.include_format_suffixes = False

router.register('users', UserModelViewSet, basename='users_route')
router.register('user-roles', UsersRoleModelViewSet, basename='users_role_route')

urlpatterns = [
    path('users/permissions/', UsersPermissionAPIView.as_view(), name='users_permissions_route'),
]
urlpatterns += router.urls