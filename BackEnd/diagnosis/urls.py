from django.urls import path

from . import views

# Every path here is prefixed with /api/ (see BackEnd/urls.py).
urlpatterns = [
    # ---- My data (logged-in user) ----
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
#     path('user_diagnoses/', views.UserDiagnosisListApiView.as_view(), name='user_diagnoses'),
#     path('user_diagnoses/<uuid:id>/', views.UserDiagnosisDetailApiView.as_view(), name='user_diagnosis_detail'),

    # ---- Admin only (everyone's data) ----
    path('diagnoses/', views.DiagnosisListApiView.as_view(), name='diagnosis_list'),
]
