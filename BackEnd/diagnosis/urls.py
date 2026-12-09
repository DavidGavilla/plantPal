from django.urls import path
from . import views

urlpatterns = [
    path('diagnoses/', views.diagnosisListApiView.as_view(), name='diagnosis_list'),
    path('diagnoses/<uuid:id>/', views.diagnosisByIdApiView.as_view(), name='diagnosis_by_id'),
    path('user_diagnoses/', views.userdiagnosisListApiView.as_view(), name='user_diagnosis_list'),
    path('diagnoses_with_problems/<uuid:id>/', views.userDiagnosisWithDiagnosisProblemSerializerByIdApiView.as_view(), name='diagnosis_with_problems_by_id'),
]
