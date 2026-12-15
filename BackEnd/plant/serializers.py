from rest_framework import serializers
from .models import plants, plantPhoto
from diagnosis.serializer import diagnosisSerializer


class plantsSerializer(serializers.ModelSerializer):
    class Meta:
        model = plants
        fields = ['id', 'name', 'cientific_name', 'Date_added', 'user', 'plant_photo']
        read_only_fields = ['id', 'Date_added', 'user']


class plantPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = plantPhoto
        fields = ['id', 'plant', 'photo']
        read_only_fields = ['id']

class plantDiagnosisSerializer(serializers.ModelSerializer):
    diagnosis = diagnosisSerializer(many=True, read_only=True)
    class Meta:
        model = plants
        fields = ['id', 'name', 'cientific_name', 'Date_added', 'user', 'plant_photo', 'diagnosis']
        read_only_fields = ['id', 'Date_added'] 


