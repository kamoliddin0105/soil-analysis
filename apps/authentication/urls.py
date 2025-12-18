from django.urls import path

from apps.authentication.views import InitSessionView, LoginView, CurrentUserView

urlpatterns = [
    path('session/', InitSessionView.as_view(), name='session_init'),
    path('token/', LoginView.as_view(), name='login_view'),
    # path('token/', JWTObtainPairView.as_view(), name='token_obtain_pair'),
    path('current-user/', CurrentUserView.as_view(), name='current_user_view'),
]
