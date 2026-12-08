"""
Views for the plant app.

This file has two kinds of views:

  - Generic views (classes): each one sets
        queryset          -> which rows the view can see
        serializer_class  -> how those rows are turned into JSON
    and DRF does the rest (fetching, 404s, building the response).
    In urls.py they are connected with .as_view().

  - Function views (@api_view): the logic is written by hand.
    In urls.py they are connected by name, without .as_view().

Views whose name starts with "User" only return the logged-in user's data
and need authentication (logged-out requests get a 403).

All URLs are prefixed with /api/ (see BackEnd/urls.py).
"""

from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from plant.models import plants, plantPhoto
from plant.serializers import plantPhotoSerializer, plantsSerializer, plantDiagnosisSerializer


# =============================================================================
# PLANTS

    # GET

class PlantListApiView(generics.ListAPIView):
    """GET /api/plants/ -> every plant, from all users."""
    queryset = plants.objects.all()
    serializer_class = plantsSerializer


class UserPlantListApiView(generics.ListAPIView):
    """GET /api/user_plants/ -> only the logged-in user's plants."""
    queryset = plants.objects.all()
    serializer_class = plantsSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Start from the queryset above and keep only this user's plants.
        qs = super().get_queryset()
        return qs.filter(user=self.request.user)


class UserPlantPhotoListApiView(generics.ListAPIView):
    """GET /api/user_plant_photos/ -> only photos of the logged-in user's plants."""
    # select_related('plant') loads each photo's plant in the same query,
    # because the filter below goes through the plant to reach the user.
    queryset = plants.objects.select_related('photos')
    serializer_class = plantPhotoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # A photo has no user field; its owner is its plant's user (plant__user).
        qs = super().get_queryset()
        return qs.filter(plant__user=self.request.user)



class PlantByIdApiView(generics.RetrieveAPIView):
    """GET /api/plants/<id>/ -> one plant by its id, or 404 if it doesn't exist."""
    queryset = plants.objects.all()
    serializer_class = plantsSerializer
    lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>


@api_view(['POST'])
def create_plant(request):
    """POST -> create a plant from the JSON body. Not connected to a URL yet."""
    serializer = plantsSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)  # 201 = created
    return Response(serializer.errors, status=400)    # 400 = invalid data


@api_view(['PUT'])
def update_plant(request, id):
    """PUT -> replace a plant's fields with the JSON body. Not connected to a URL yet."""
    try:
        plant = plants.objects.get(id=id)
    except plants.DoesNotExist:
        return Response({'error': 'Plant not found'}, status=404)

    # Passing the existing plant + new data makes save() update it, not create a new one.
    serializer = plantsSerializer(plant, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)

    # GET




# PLANTS
# =============================================================================


# =============================================================================
# PLANT PHOTOS
# =============================================================================

class PlantPhotoListApiView(generics.ListAPIView):
    """GET /api/plant_photos/ -> every photo, from all users."""
    queryset = plantPhoto.objects.all()
    serializer_class = plantPhotoSerializer


# =============================================================================
# PLANTS WITH THEIR DIAGNOSES
# plantDiagnosisSerializer nests each plant's diagnoses inside the plant.
# prefetch_related('diagnosis') loads all diagnoses in one extra query
# instead of one query per plant.
# =============================================================================

class plantWithDiagnosisListApiView(generics.ListAPIView):
    """GET /api/plants_with_diagnosis_list/ -> every plant with its diagnoses."""
    queryset = plants.objects.prefetch_related('diagnosis')
    serializer_class = plantDiagnosisSerializer


class UserPlantWithDiagnosisListApiView(generics.ListAPIView):
    """GET /api/user_plants_with_diagnosis/ -> the logged-in user's plants with their diagnoses."""
    queryset = plants.objects.prefetch_related('diagnosis')
    serializer_class = plantDiagnosisSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(user=self.request.user)


class PlantWithDiagnosisByIdApiView(generics.RetrieveAPIView):
    """GET /api/plants_with_diagnosis/<id>/ -> one plant with its diagnoses."""
    queryset = plants.objects.prefetch_related('diagnosis')
    serializer_class = plantDiagnosisSerializer
    lookup_field = 'id'
