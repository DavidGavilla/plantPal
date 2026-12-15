"""
URLs for user accounts. Every path here is prefixed with /api/auth/
(see BackEnd/urls.py), e.g. 'login/' -> /api/auth/login/.

register/ and me/ are our own views (user/views.py).
login/, refresh/ and logout/ are simplejwt's ready-made views: we only give
them a URL. They are public on their own (they set no authentication and no
permission internally), because you use them to log in.
"""

from django.urls import path
from rest_framework_simplejwt.views import (
    TokenBlacklistView,
    TokenObtainPairView,
    TokenRefreshView,
)

from . import views

urlpatterns = [
    # POST email, password, first_name, last_name, phone_number
    # -> 201 + {"user": ..., "access": ..., "refresh": ...} (registered AND logged in)
    path('register/', views.RegisterApiView.as_view(), name='register'),

    # POST email + password -> {"access": ..., "refresh": ...}
    # It asks for "email" (not "username") because the model's USERNAME_FIELD is 'email'.
    path('login/', TokenObtainPairView.as_view(), name='login'),

    # POST {"refresh": ...} -> {"access": ...} (a new access token)
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # POST {"refresh": ...} -> 200, and that refresh token is blacklisted (can't be used again)
    path('logout/', TokenBlacklistView.as_view(), name='logout'),

    # GET / PUT / PATCH my own profile (needs Authorization: Bearer <access>)
    path('me/', views.MeApiView.as_view(), name='me'),
]
