from rest_framework import serializers

from .models import Diagnosis, DiagnosisProblem

DIAGNOSIS_FIELDS = [
    'id', 'photo', 'description', 'health_probability', 'health_status',
    'ai_provider', 'raw_ai_response', 'created_at',
]


class DiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diagnosis
        fields = DIAGNOSIS_FIELDS
        read_only_fields = DIAGNOSIS_FIELDS


class DiagnosisProblemSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiagnosisProblem
        fields = ['id', 'diagnosis', 'problem_name', 'probability', 'description', 'treatment', 'prevention', 'severity']
        read_only_fields = fields


class DiagnosisWithProblemsSerializer(serializers.ModelSerializer):
    # Nests the diagnosis's problems (related_name='problems' in the model).
    problems = DiagnosisProblemSerializer(many=True, read_only=True)

    class Meta:
        model = Diagnosis
        fields = DIAGNOSIS_FIELDS + ['problems']
        read_only_fields = fields
