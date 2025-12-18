from django.db.models import Q, Value
from django.db.models.functions import Concat
from django_filters import FilterSet, CharFilter, NumberFilter, UUIDFilter

from apps.authentication.models import User, Role


class UserListFilter(FilterSet):
    search = CharFilter(method='search_filter')
    is_active = NumberFilter(method='filter_is_active')
    role = UUIDFilter(method='role_filter')

    @staticmethod
    def role_filter(queryset, name, value):
        return queryset.filter(role=value)

    @staticmethod
    def filter_is_active(queryset, name, value):
        return queryset.filter(is_active=bool(value))

    @staticmethod
    def search_filter(queryset, name, value):
        return (
            queryset
            .annotate(
                full_name=Concat(
                    'last_name', Value(' '),
                    'first_name', Value(' '),
                    'middle_name',
                )
            )
            .filter(
                Q(username__icontains=value) | Q(full_name__icontains=value)
            )
        )

    class Meta:
        model = User
        fields = ['search',
                  'is_active',
                  'role', ]


class RoleListFilter(FilterSet):
    search = CharFilter(method='search_filter')
    is_active = NumberFilter(method='filter_is_active')

    @staticmethod
    def filter_is_active(queryset, name, value):
        return queryset.filter(is_active=bool(value))

    @staticmethod
    def search_filter(queryset, name, value):
        return queryset.filter(Q(name__icontains=value))

    class Meta:
        model = Role
        fields = ['search',
                  'is_active', ]
