from django.urls import path
from rest_framework import routers

from . import views

# Every path here is prefixed with /api/ (see BackEnd/urls.py).
# Pattern: one URL for the collection (list/create) and one with <uuid:id>
# for a single object (retrieve/update/delete).
urlpatterns = [
    # ---- My data (logged-in user) ----
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
#     path('user_plant_photos/', views.UserPlantPhotoListCreateApiView.as_view(), name='user_plant_photos'),
#     path('user_plant_photos/<uuid:id>/', views.UserPlantPhotoDetailApiView.as_view(), name='user_plant_photo_detail'),

    # ---- Admin only (everyone's data) ----
    path('plants/', views.PlantListApiView.as_view(), name='plant_list'),
    path('plant_photos/', views.PlantPhotoListApiView.as_view(), name='plant_photo_list'),
    path('plants_with_diagnosis/', views.PlantWithDiagnosisListApiView.as_view(), name='plant_with_diagnosis_list'),
    path('plants_with_diagnosis/<uuid:id>/', views.PlantWithDiagnosisByIdApiView.as_view(), name='plant_with_diagnosis_by_id'),


    ]

# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# routers = routers.SimpleRouter()
# routers.register('user_plant',views.PlantViewSet)
# urlpatterns += routers.urls 
