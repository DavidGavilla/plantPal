from rest_framework import serializers
from .models import diagnosis

class diagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = diagnosis
        fields = ['id', 'name', 'description', 'plant']
        read_only_fields = ['id']
