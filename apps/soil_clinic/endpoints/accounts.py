from django.urls import path

from apps.soil_clinic.routes.accounts import AccountingViewSet

urlpatterns = [
    path('accounting/applications/', AccountingViewSet.as_view({'get': 'list'}), name='applications-list'),

    path('accounting/applications/<uuid:pk>/', AccountingViewSet.as_view({'get': 'retrieve'}), name='applications-detail'),

    path('accounting/applications/<uuid:pk>/upload-files/', AccountingViewSet.as_view({'patch': 'upload_files'}),
         name='applications-upload-files'),

    path('accounting/applications/<uuid:pk>/approve/', AccountingViewSet.as_view({'post': 'approve'}), name='applications-approve'),

    path('accounting/applications/<uuid:pk>/reject/', AccountingViewSet.as_view({'post': 'reject'}), name='applications-reject'),
]
