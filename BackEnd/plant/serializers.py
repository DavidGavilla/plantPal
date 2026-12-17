from rest_framework import serializers

from diagnosis.serializer import DiagnosisSerializer

from .models import Plant, PlantPhoto

PLANT_FIELDS = [
    'id', 'workspace', 'name', 'scientific_name', 'date_added', 'created_by',
    'plant_photo', 'latitude', 'longitude',
]


class PlantSerializer(serializers.ModelSerializer):
    """Create (POST) and read (GET). `workspace` is writable: send it on create."""

    class Meta:
        model = Plant
        fields = PLANT_FIELDS
        # created_by is set from the logged-in user, never from the body.
        read_only_fields = ['id', 'date_added', 'created_by']


class PlantUpdateSerializer(serializers.ModelSerializer):
    """
    Only for PUT/PATCH: `workspace` is read-only, so a plant can't be moved
    into another workspace (possibly someone else's). The view must pick it
    in get_serializer_class (same idea as ScheduleUpdateSerializer).
    """

    class Meta:
        model = Plant
        fields = PLANT_FIELDS
        read_only_fields = ['id', 'workspace', 'date_added', 'created_by']


class PlantPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlantPhoto
        fields = ['id', 'plant', 'photo', 'taken_at', 'source', 'analysis_status']
        # source: photos sent through the API are always uploads (set by the model default).
        # analysis_status: only the AI worker changes it.
        read_only_fields = ['id', 'source', 'analysis_status']


class PlantDiagnosisSerializer(serializers.ModelSerializer):
    """A plant with every diagnosis of every one of its photos."""

    diagnoses = serializers.SerializerMethodField()

    class Meta:
        model = Plant
        fields = PLANT_FIELDS + ['diagnoses']
        read_only_fields = fields

    def get_diagnoses(self, plant: Plant) -> list:
        # Diagnoses hang from photos now (plant -> photos -> diagnoses).
        # .all() reuses the view's prefetch_related('photos__diagnoses'): no extra queries.
        diagnoses = [d for photo in plant.photos.all() for d in photo.diagnoses.all()]
        return DiagnosisSerializer(diagnoses, many=True).data
