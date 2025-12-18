from rest_framework.permissions import BasePermission


class HasLaboratoryPermission(BasePermission):
    """
    Faqat Laboratoriya roliga ega foydalanuvchilar uchun
    Role ID: 3167d6ee-5eed-4e9c-8d35-f4235bef77da
    """
    message = "Sizda laboratoriya bo'limiga kirish huquqi yo'q"

    LABORATORY_ROLE_ID = '3167d6ee-5eed-4e9c-8d35-f4235bef77da'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Admin har doim kirishi mumkin
        admin_role_id = 'c6a26b18-d6e7-4443-9de4-e8de391e9c3c'
        user_role_ids = list(request.user.role.values_list('id', flat=True))

        # Convert UUIDs to strings for comparison
        user_role_ids = [str(role_id) for role_id in user_role_ids]

        return admin_role_id in user_role_ids or self.LABORATORY_ROLE_ID in user_role_ids


class HasConclusionPermission(BasePermission):
    """
    Faqat Kanselyariya roliga ega foydalanuvchilar uchun (Xulosa yozish)
    Role ID: 15a90877-87dc-4670-bc3b-64ff5780d132
    """
    message = "Sizda xulosa bo'limiga kirish huquqi yo'q"

    CONCLUSION_ROLE_ID = '15a90877-87dc-4670-bc3b-64ff5780d132'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        admin_role_id = 'c6a26b18-d6e7-4443-9de4-e8de391e9c3c'
        user_role_ids = [str(role_id) for role_id in request.user.role.values_list('id', flat=True)]

        return admin_role_id in user_role_ids or self.CONCLUSION_ROLE_ID in user_role_ids


class HasExpertisePermission(BasePermission):
    """
    Faqat Ekspertiza roliga ega foydalanuvchilar uchun
    Role ID: b901d89a-60c4-49fd-8878-8d0a5254b2da
    """
    message = "Sizda ekspertiza bo'limiga kirish huquqi yo'q"

    EXPERTISE_ROLE_ID = 'b901d89a-60c4-49fd-8878-8d0a5254b2da'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        admin_role_id = 'c6a26b18-d6e7-4443-9de4-e8de391e9c3c'
        user_role_ids = [str(role_id) for role_id in request.user.role.values_list('id', flat=True)]

        return admin_role_id in user_role_ids or self.EXPERTISE_ROLE_ID in user_role_ids


class HasAccountingPermission(BasePermission):
    """
    Faqat Buxgalteriya roliga ega foydalanuvchilar uchun
    Role ID: 4868c66b-87d6-477a-bead-8019b2909f25
    """
    message = "Sizda buxgalteriya bo'limiga kirish huquqi yo'q"

    ACCOUNTING_ROLE_ID = '4868c66b-87d6-477a-bead-8019b2909f25'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        admin_role_id = 'c6a26b18-d6e7-4443-9de4-e8de391e9c3c'
        user_role_ids = [str(role_id) for role_id in request.user.role.values_list('id', flat=True)]

        return admin_role_id in user_role_ids or self.ACCOUNTING_ROLE_ID in user_role_ids


class HasRegionalPermission(BasePermission):
    """
    Faqat Hududiy bo'lim roliga ega foydalanuvchilar uchun
    Role ID: 7ee64f22-a8e4-4e56-9ff0-b5197c86d01f
    """
    message = "Sizda hududiy bo'limga kirish huquqi yo'q"

    REGIONAL_ROLE_ID = '7ee64f22-a8e4-4e56-9ff0-b5197c86d01f'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        admin_role_id = 'c6a26b18-d6e7-4443-9de4-e8de391e9c3c'
        user_role_ids = [str(role_id) for role_id in request.user.role.values_list('id', flat=True)]

        return admin_role_id in user_role_ids or self.REGIONAL_ROLE_ID in user_role_ids