
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .serializer import RegisterSerializer, UserSerializer


class RegisterApiView(generics.CreateAPIView):
    """
    POST /api/auth/register/ -> create an account (public).

    CreateAPIView only has POST, so nobody can list or read users from here.
    The serializer's create() calls create_user(), which hashes the password.
    """
    serializer_class = RegisterSerializer
    # You can't be logged in before you have an account.
    permission_classes = [AllowAny]
    # Skip authentication entirely: an old or broken token sent by the client
    # would otherwise make JWTAuthentication answer 401 before we get here.
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        # Same as CreateAPIView.create(), but the answer also carries tokens,
        # so the client is logged in right away (no extra call to /login/).
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # for_user() is what /login/ uses inside: refresh token + its access token.
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                'user': serializer.data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


class MeApiView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/auth/me/ -> my profile
    PUT   /api/auth/me/ -> replace my editable fields (send all of them)
    PATCH /api/auth/me/ -> change only the fields sent

    No DELETE on purpose: deleting a user also deletes all their plants
    (CASCADE). That deserves its own endpoint that asks for the password.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # The object is always the logged-in user (filled in from the JWT).
        # No id in the URL, so nobody can ask for someone else's profile,
        # and no queryset or lookup_field is needed.
        return self.request.user