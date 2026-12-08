from django.urls import path
from . import views

urlpatterns = [
    path('plants/', views.PlantListApiView.as_view(), name='plant_list'),
    path('user_plants/', views.UserPlantListApiView.as_view(), name='user_plant_list'),
    path('user_plant_photos/', views.UserPlantPhotoListApiView.as_view(), name='user_plant_photo_list'),
    path('plant_photos/', views.PlantPhotoListApiView.as_view(), name='plant_photo_list'),
    path('plants_with_diagnosis_list/', views.plantWithDiagnosisListApiView.as_view(), name='plant_with_diagnosis_list'),
    path('user_plants_with_diagnosis/', views.UserPlantWithDiagnosisListApiView.as_view(), name='user_plant_with_diagnosis_list'),
    path('plants/<uuid:id>/', views.PlantByIdApiView.as_view(), name='plant_by_id'),
    path('plants_with_diagnosis/<uuid:id>/', views.PlantWithDiagnosisByIdApiView.as_view(), name='plant_with_diagnosis_by_id'),
]

