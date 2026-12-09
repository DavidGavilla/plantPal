from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from diagnosis.models import diagnosis
from diagnosis.serializer import diagnosisSerializer, diagnosisWithDiagnosisProblemSerializer


class diagnosisListApiView(generics.ListAPIView):
    """GET /api/diagnoses/ -> every diagnosis, from all users (admins only)."""
    permission_classes = [IsAdminUser]
    queryset = diagnosis.objects.all()
    serializer_class = diagnosisSerializer


class diagnosisByIdApiView(generics.RetrieveAPIView):
    """GET /api/diagnoses/<id>/ -> one of the logged-in user's diagnoses, or 404."""
    permission_classes = [IsAuthenticated]
    queryset = diagnosis.objects.all()
    serializer_class = diagnosisSerializer
    lookup_field = 'id'

    def get_queryset(self):
        # A diagnosis has no user field; its owner is its plant's user (plant__user).
        qs = super().get_queryset()
        return qs.filter(plant__user=self.request.user)


class userdiagnosisListApiView(generics.ListAPIView):
    """GET /api/user_diagnoses/ -> only the logged-in user's diagnoses."""
    permission_classes = [IsAuthenticated]
    queryset = diagnosis.objects.all()
    serializer_class = diagnosisSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(plant__user=self.request.user)


class userDiagnosisWithDiagnosisProblemSerializerByIdApiView(generics.RetrieveAPIView):
    """GET /api/diagnoses_with_problems/<id>/ -> one of the logged-in user's diagnoses with its problems."""
    permission_classes = [IsAuthenticated]
    # prefetch_related loads the problems in one extra query.
    queryset = diagnosis.objects.prefetch_related('diagnosisProblems')
    serializer_class = diagnosisWithDiagnosisProblemSerializer
    lookup_field = 'id'

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(plant__user=self.request.user)
