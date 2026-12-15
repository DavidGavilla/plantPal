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
  - "User..." views: only the logged-in user's data. OwnedByUserMixin
    (core/mixins.py) filters every query by owner, so other users' rows
    answer 404.
  - Admin views: everyone's data, only for staff users (IsAdminUser).

PUT vs PATCH: PUT replaces the object, so every required field must be sent.
PATCH changes only the fields sent; it is usually what a frontend uses.

All URLs are prefixed with /api/ (see BackEnd/urls.py).
"""

# Third-party packages (django-filter, DRF), alphabetical.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAdminUser, IsAuthenticated

# This project's apps.
from core.mixins import OwnedByUserMixin
from plant.filter import plantFilter
from plant.models import plantPhoto, plants
from plant.serializers import plantDiagnosisSerializer, plantPhotoSerializer, plantsSerializer

# =============================================================================
# MY PLANTS (logged-in user)
# =============================================================================

class PlantViewSet(viewsets.ModelViewSet):
    queryset = plants.objects.all().order_by('-Date_added')
    permission_classes = [IsAuthenticated]
    serializer_class = plantsSerializer
    pagination_class = PageNumberPagination
    filterset_class = plantFilter
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
    ]
    search_fields = ['name', 'cientific_name']

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

    def perform_create(self, serializer_class):
        serializer_class.save(user = self.request.user)


    

# =============================================================================
# MY PLANT PHOTOS (logged-in user)
# A photo has no user field: its owner is its plant's user -> 'plant__user'.
# Photos are uploaded or deleted, never edited, so there is no PUT/PATCH.
# =============================================================================

class UserPlantPhotoListCreateApiView(OwnedByUserMixin, generics.ListCreateAPIView):
    """
    GET  /api/user_plant_photos/  -> photos of my plants
    POST /api/user_plant_photos/  -> upload a photo to one of my plants.
                                     Send it as multipart/form-data with the
                                     fields `plant` (its id) and `photo` (the file).
    """
    # select_related('plant') loads each photo's plant in the same query,
    # because the owner filter goes through the plant.
    queryset = plantPhoto.objects.select_related('plant')
    serializer_class = plantPhotoSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'

    def perform_create(self, serializer):
        # The body says which plant the photo is for. The owner filter only
        # protects reads, so check here that the chosen plant is mine;
        # otherwise anyone could add photos to someone else's plant.
        if serializer.validated_data['plant'].user != self.request.user:
            raise PermissionDenied("You can only add photos to your own plants.")
        serializer.save()


class UserPlantPhotoDetailApiView(OwnedByUserMixin, generics.RetrieveDestroyAPIView):
    """
    GET    /api/user_plant_photos/<id>/  -> one photo of my plants
    DELETE /api/user_plant_photos/<id>/  -> delete it (204)
    """
    queryset = plantPhoto.objects.select_related('plant')
    serializer_class = plantPhotoSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'
    lookup_field = 'id'


# =============================================================================
# ADMIN ONLY (staff users see everyone's data)
# =============================================================================

class PlantListApiView(generics.ListAPIView):
    """GET /api/plants/ -> every plant, from all users."""
    queryset = plants.objects.all()
    serializer_class = plantsSerializer
    permission_classes = [IsAdminUser]


class PlantPhotoListApiView(generics.ListAPIView):
    """GET /api/plant_photos/ -> every photo, from all users."""
    queryset = plantPhoto.objects.all()
    serializer_class = plantPhotoSerializer
    permission_classes = [IsAdminUser]


class PlantWithDiagnosisListApiView(generics.ListAPIView):
    """GET /api/plants_with_diagnosis/ -> every plant with its diagnoses."""
    queryset = plants.objects.prefetch_related('diagnosis')
    serializer_class = plantDiagnosisSerializer
    permission_classes = [IsAdminUser]


class PlantWithDiagnosisByIdApiView(generics.RetrieveAPIView):
    """GET /api/plants_with_diagnosis/<id>/ -> any plant with its diagnoses."""
    queryset = plants.objects.prefetch_related('diagnosis')
    serializer_class = plantDiagnosisSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'id'

