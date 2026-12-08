from rest_framework.decorators import api_view
from rest_framework.response import Response
from diagnosis.models import diagnosis
from diagnosis.serializer import diagnosisSerializer


@api_view(['GET'])
def diagnosis_list(request):
    all_diagnoses = diagnosis.objects.all()
    serializer = diagnosisSerializer(all_diagnoses, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def diagnosis_by_id(request, id):
    try:
        one_diagnosis = diagnosis.objects.get(id=id)
    except diagnosis.DoesNotExist:
        return Response({'error': 'Diagnosis not found'}, status=404)
    serializer = diagnosisSerializer(one_diagnosis)
    return Response(serializer.data)
