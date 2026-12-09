from rest_framework import serializers
from .models import diagnosis, diagnosisProblem


DIAGNOSIS_FIELDS = ['id', 'name', 'description', 'plant', 'healthProbability', 'healthStatus', 'aiProvider', 'rawAiResponse', 'createdAt']


class diagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = diagnosis
        fields = DIAGNOSIS_FIELDS
        read_only_fields = DIAGNOSIS_FIELDS


class diagnosisProblemSerializer(serializers.ModelSerializer):
    class Meta:
        model = diagnosisProblem
        fields = ['id', 'diagnosis', 'problemName', 'probability', 'description', 'treatment', 'prevention', 'severity']
        read_only_fields = fields


class diagnosisWithDiagnosisProblemSerializer(serializers.ModelSerializer):
    # Nests the diagnosis's problems (related_name='diagnosisProblems' in the model).
    diagnosisProblems = diagnosisProblemSerializer(many=True, read_only=True)

    class Meta:
        model = diagnosis
        fields = DIAGNOSIS_FIELDS + ['diagnosisProblems']
        read_only_fields = fields
