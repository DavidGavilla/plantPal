"""
Views for the diagnosis app, built with DRF generic views.

Users never create or edit a diagnosis by hand: the AI creates them (that
endpoint is still to be built). So users can only read and delete their own
diagnoses, and the generic views chosen below enforce that: any POST, PUT or
PATCH answers 405 Method Not Allowed automatically.

A diagnosis has no user field: access goes through the plant of its photo,
so the user views set plant_path = 'photo__plant' (see membership/access.py).
Any member of the plant can read; only owners can delete.

All URLs are prefixed with /api/ (see BackEnd/urls.py).
"""

from rest_framework import generics
from rest_framework.permissions import IsAdminUser

from diagnosis.models import Diagnosis
from diagnosis.serializer import DiagnosisSerializer, DiagnosisWithProblemsSerializer
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from membership.access import PlantAccessMixin


# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# # =============================================================================
# # MY DIAGNOSES (logged-in user)
# # =============================================================================
#
# class UserDiagnosisListApiView(PlantAccessMixin, generics.ListAPIView):
#     """GET /api/user_diagnoses/ -> diagnoses of my plants (without their problems)."""
#     queryset = Diagnosis.objects.all()
#     serializer_class = DiagnosisSerializer
#     plant_path = 'photo__plant'
#
#
# class UserDiagnosisDetailApiView(PlantAccessMixin, generics.RetrieveDestroyAPIView):
#     """
#     GET    /api/user_diagnoses/<id>/ -> one of my diagnoses, with its problems
#     DELETE /api/user_diagnoses/<id>/ -> delete it (204, owners only); its problems go too
#     """
#     # select_related: the delete permission reads photo.plant.
#     # prefetch_related loads the diagnosis's problems in one extra query.
#     queryset = Diagnosis.objects.select_related('photo__plant').prefetch_related('problems')
#     serializer_class = DiagnosisWithProblemsSerializer
#     plant_path = 'photo__plant'
#     lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>


# =============================================================================
# ADMIN ONLY (staff users see everyone's data)
# =============================================================================

class DiagnosisListApiView(generics.ListAPIView):
    """GET /api/diagnoses/ -> every diagnosis, from all users."""
    queryset = Diagnosis.objects.all()
    serializer_class = DiagnosisSerializer
    permission_classes = [IsAdminUser]
