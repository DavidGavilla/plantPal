"""
Views for the plant app, built only with DRF generic views.

How a generic view works
------------------------
Each class sets three things and DRF writes the rest (reading the JSON,
validating it, saving, choosing the status code, answering 404...):
    queryset            -> which rows the view starts from
    serializer_class    -> how a row is turned into JSON and back
    permission_classes  -> who may call it

The parent class decides which HTTP methods exist:
    ListCreateAPIView             GET (list)   POST (create)
    RetrieveUpdateDestroyAPIView  GET (one)    PUT, PATCH (update)   DELETE
    RetrieveDestroyAPIView        GET (one)    DELETE
    ListAPIView / RetrieveAPIView GET only
Any other method answers 405 Method Not Allowed automatically.

Two families of views
---------------------
  - "User..." views: only the plants the logged-in user is a member of.
    PlantAccessMixin (membership/access.py) filters every query by
    membership, so other users' rows answer 404. Any member can read;
    only owners can create, edit or delete (viewers get 403).
  - Admin views: everyone's data, only for staff users (IsAdminUser).

PUT vs PATCH: PUT replaces the object, so every required field must be sent.
PATCH changes only the fields sent; it is usually what a frontend uses.

All URLs are prefixed with /api/ (see BackEnd/urls.py).
"""

# Third-party packages (django-filter, DRF), alphabetical.
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from django.db import transaction
# from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAdminUser

# This project's apps.
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from membership.access import PlantAccessMixin, require_owner
# from membership.models import Membership
from plant.filter import PlantFilter
from plant.models import Plant, PlantPhoto
from plant.serializers import PlantDiagnosisSerializer, PlantPhotoSerializer, PlantSerializer

# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# # =============================================================================
# # MY PLANTS (logged-in user)
# # =============================================================================
#
# class PlantViewSet(PlantAccessMixin, viewsets.ModelViewSet):
#     queryset = Plant.objects.all().order_by('-date_added')
#     plant_path = ''   # this model IS the plant
#     serializer_class = PlantSerializer
#     pagination_class = PageNumberPagination
#     filterset_class = PlantFilter
#     filter_backends = [
#         DjangoFilterBackend,
#         filters.SearchFilter,
#     ]
#     search_fields = ['name', 'scientific_name']
#
#     def perform_create(self, serializer):
#         # atomic: the plant and its owner membership are saved together or not
#         # at all. A plant with no owner would be invisible to everyone.
#         with transaction.atomic():
#             plant = serializer.save(created_by=self.request.user)
#             Membership.objects.create(user=self.request.user, plant=plant, role=Membership.Role.OWNER)
#
#
# # =============================================================================
# # MY PLANT PHOTOS (logged-in user)
# # A photo has no user field: access goes through its plant -> plant_path = 'plant'.
# # Photos are uploaded or deleted, never edited, so there is no PUT/PATCH.
# # =============================================================================
#
# class UserPlantPhotoListCreateApiView(PlantAccessMixin, generics.ListCreateAPIView):
#     """
#     GET  /api/user_plant_photos/  -> photos of my plants
#     POST /api/user_plant_photos/  -> upload a photo to one of my plants.
#                                      Send it as multipart/form-data with the
#                                      fields `plant` (its id) and `photo` (the file).
#     """
#     # select_related('plant') loads each photo's plant in the same query,
#     # because the owner filter goes through the plant.
#     queryset = PlantPhoto.objects.select_related('plant')
#     serializer_class = PlantPhotoSerializer
#     plant_path = 'plant'
#
#     def perform_create(self, serializer):
#         # The body says which plant the photo is for. The membership filter only
#         # protects reads, so check here that I own the chosen plant;
#         # otherwise anyone (or a viewer) could add photos to it.
#         require_owner(self.request.user, serializer.validated_data['plant'],
#                       "You can only add photos to plants you own.")
#         serializer.save()
#
#
# class UserPlantPhotoDetailApiView(PlantAccessMixin, generics.RetrieveDestroyAPIView):
#     """
#     GET    /api/user_plant_photos/<id>/  -> one photo of my plants (any member)
#     DELETE /api/user_plant_photos/<id>/  -> delete it (204, owners only)
#     """
#     queryset = PlantPhoto.objects.select_related('plant')
#     serializer_class = PlantPhotoSerializer
#     plant_path = 'plant'
#     lookup_field = 'id'


# =============================================================================
# ADMIN ONLY (staff users see everyone's data)
# =============================================================================

class PlantListApiView(generics.ListAPIView):
    """GET /api/plants/ -> every plant, from all users."""
    queryset = Plant.objects.all()
    serializer_class = PlantSerializer
    permission_classes = [IsAdminUser]


class PlantPhotoListApiView(generics.ListAPIView):
    """GET /api/plant_photos/ -> every photo, from all users."""
    queryset = PlantPhoto.objects.all()
    serializer_class = PlantPhotoSerializer
    permission_classes = [IsAdminUser]


class PlantWithDiagnosisListApiView(generics.ListAPIView):
    """GET /api/plants_with_diagnosis/ -> every plant with its diagnoses."""
    queryset = Plant.objects.prefetch_related('photos__diagnoses')
    serializer_class = PlantDiagnosisSerializer
    permission_classes = [IsAdminUser]


class PlantWithDiagnosisByIdApiView(generics.RetrieveAPIView):
    """GET /api/plants_with_diagnosis/<id>/ -> any plant with its diagnoses."""
    queryset = Plant.objects.prefetch_related('photos__diagnoses')
    serializer_class = PlantDiagnosisSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'id'

