import re

from django.db import transaction
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from apps.authentication.models import Role, RolePermission, PermissionTypes, User, UserRole


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.ListSerializer(source='role_permissions', child=serializers.ChoiceField(
        choices=PermissionTypes.choices,
    ))

    def update(self, instance, validated_data):
        permissions = validated_data.pop('role_permissions', [])
        role = get_object_or_404(Role, pk=instance.id)
        role.role_permissions.all().delete()
        for permission in permissions:
            RolePermission.objects.create(role=role, permission=permission)
        return instance

    def create(self, validated_data):
        with transaction.atomic():
            user = self.context['request'].user

            permissions = validated_data.pop('role_permissions', [])
            role = Role.objects.create(created_by_id=user.id, **validated_data)
            for permission in permissions:
                RolePermission.objects.create(role=role, permission=permission)
            return role

    class Meta:
        model = Role
        fields = [
            'id',
            'name',
            'permissions',
        ]


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Role.objects.all(),
        required=False,
        source='active_roles'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # On update (instance exists), make password not required
        if self.instance:
            self.fields['password'].required = False

    @staticmethod
    def validate_password(value):
        """
        Check if the password contains at least:
        - One uppercase letter
        - One lowercase letter
        - One number
        - At least 8 characters
        """
        errors = []
        if not re.search(r'[A-Z]', value):
            errors.append("Parol kamida bitta katta harfni o'z ichiga olishi kerak. ")
        if not re.search(r'[a-z]', value):
            errors.append("Parol kamida bitta kichik harfni o'z ichiga olishi kerak. ")
        if not re.search(r'\d', value):
            errors.append("Parol kamida bitta raqamni o'z ichiga olishi kerak. ")
        if len(value) < 8:
            errors.append("Parol kamida 8 ta belgidan iborat bo'lishi kerak. ")
        if errors:
            raise serializers.ValidationError(''.join(errors))
        return value

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        new_active_roles = validated_data.pop('active_roles', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        if new_active_roles:
            (
                UserRole.objects
                .exclude(role_id__in=new_active_roles)
                .filter(user=instance)
                .update(is_deleted=True)
            )
            for role in list(instance.users_roles.values_list('role_id', flat=True)):
                role_instance = Role.all_objects.get(pk=role)
                if role_instance in new_active_roles:
                    new_active_roles.remove(role_instance)
            instance.role.add(*new_active_roles)
        instance.save()
        return instance

    def create(self, validated_data):
        active_roles = validated_data.pop('active_roles', [])
        user = User.objects.create_user(**validated_data)
        if active_roles:
            (
                UserRole.objects
                .exclude(role_id__in=active_roles)
                .filter(user=user)
                .update(is_deleted=True)
            )
            user.role.add(*active_roles)
        user.save()
        return user

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'password',
            'first_name',
            'last_name',
            'middle_name',
            'is_active',
            'pinfl',
            'region',
            'district',
            'role',
            'email'
        ]
