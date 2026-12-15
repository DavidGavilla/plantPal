"""
Views for the diagnosis app, built with DRF generic views.

Users never create or edit a diagnosis by hand: the AI creates them (that
endpoint is still to be built). So users can only read and delete their own
diagnoses, and the generic views chosen below enforce that: any POST, PUT or
PATCH answers 405 Method Not Allowed automatically.

A diagnosis has no user field: its owner is its plant's user, so the user
views set owner_field = 'plant__user' (see core/mixins.py).

All URLs are prefixed with /api/ (see BackEnd/urls.py).
"""

from rest_framework import generics
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from core.mixins import OwnedByUserMixin
from diagnosis.models import diagnosis
from diagnosis.serializer import diagnosisSerializer, diagnosisWithDiagnosisProblemSerializer


# =============================================================================
# MY DIAGNOSES (logged-in user)
# =============================================================================

class UserDiagnosisListApiView(OwnedByUserMixin, generics.ListAPIView):
    """GET /api/user_diagnoses/ -> diagnoses of my plants (without their problems)."""
    queryset = diagnosis.objects.all()
    serializer_class = diagnosisSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'


class UserDiagnosisDetailApiView(OwnedByUserMixin, generics.RetrieveDestroyAPIView):
    """
    GET    /api/user_diagnoses/<id>/ -> one of my diagnoses, with its problems
    DELETE /api/user_diagnoses/<id>/ -> delete it (204); its problems go too
    """
    # prefetch_related loads the diagnosis's problems in one extra query.
    queryset = diagnosis.objects.prefetch_related('diagnosisProblems')
    serializer_class = diagnosisWithDiagnosisProblemSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'
    lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>


# =============================================================================
# ADMIN ONLY (staff users see everyone's data)
# =============================================================================

class DiagnosisListApiView(generics.ListAPIView):
    """GET /api/diagnoses/ -> every diagnosis, from all users."""
    queryset = diagnosis.objects.all()
    serializer_class = diagnosisSerializer
    permission_classes = [IsAdminUser]
