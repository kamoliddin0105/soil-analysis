from django.utils.timezone import now
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.agro_soiles.filters import UserListFilter, RoleListFilter
from apps.agro_soiles.serializers.users import RoleSerializer
from apps.agro_soiles.serializers.users import UserSerializer
from apps.authentication.models import Role, PermissionTypes, User
from config.core.permissions import UniversalPermission
from config.views import BaseModelViewSet


class UsersPermissionAPIView(APIView):
    permission_classes = [IsAuthenticated]
    router_name = 'ROLE'

    @staticmethod
    def get_action():
        return 'list'

    def get(self, request, *args, **kwargs):
        permissions = PermissionTypes.choices
        response = {}
        for code, value in permissions:
            permission_category = code.split('_')[-1]
            if permission_category not in response:
                response[permission_category] = {'name': PermissionTypes.category_name(permission_category),
                                                 'permissions': []}

            response[permission_category]['permissions'].append({
                'code': code,
                'description': value
            })
        return Response(response)


class UserModelViewSet(BaseModelViewSet):
    queryset = (
        User.objects
        .filter(is_deleted=False)
    )
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, UniversalPermission]
    filterset_class = UserListFilter
    filter_backends = [DjangoFilterBackend, OrderingFilter, ]
    ordering = ['created_at']
    router_name = 'USER'

    def get_queryset(self):
        user = self.request.user

        queryset = super().get_queryset().exclude(role='c6a26b18-d6e7-4443-9de4-e8de391e9c3c') # Admin role_id
        if user.region_id:
            queryset = queryset.filter(region_id=user.region_id)
        if user.district_id:
            queryset = queryset.filter(district_id=user.district_id)
        return queryset.exclude(id=user.id).distinct()

    def destroy(self, request, *args, **kwargs):
        instance: User = self.get_object()
        instance.temp_pinfl = instance.pinfl
        instance.temp_username = instance.username
        instance.pinfl = None
        instance.username = None
        instance.is_deleted = True
        instance.deleted_by_id = request.user.id
        instance.deleted_at = now()
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UsersRoleModelViewSet(BaseModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, UniversalPermission]
    filterset_class = RoleListFilter
    filter_backends = [DjangoFilterBackend, OrderingFilter, ]
    ordering = ['created_at']
    router_name = 'ROLE'

    def get_queryset(self):
        user = self.request.user
        user_roles = user.role.all()
        queryset = super().get_queryset()
        if user_roles.filter(id='c6a26b18-d6e7-4443-9de4-e8de391e9c3c'): # Admin role_id
            return queryset
        return queryset

    def destroy(self, request, *args, **kwargs):
        return Response({'detail': 'Method not allowed', 'status': status.HTTP_405_METHOD_NOT_ALLOWED},
                        status=status.HTTP_405_METHOD_NOT_ALLOWED)
