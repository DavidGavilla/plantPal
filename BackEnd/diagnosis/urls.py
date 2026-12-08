from django.urls import path
from . import views

urlpatterns = [
    path('diagnoses/', views.diagnosis_list, name='diagnosis_list'),
    path('diagnoses/<uuid:id>/', views.diagnosis_by_id, name='diagnosis_by_id'),
]
