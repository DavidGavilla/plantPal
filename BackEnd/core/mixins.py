from rest_framework.exceptions import PermissionDenied

"""
Mixins shared by the views of every app.

A mixin is a small class that adds one behaviour to another class. You list it
next to the generic view, and the view gets that behaviour for free:

    class UserPlantListCreateApiView(OwnedByUserMixin, generics.ListCreateAPIView):
        ...

Rule for this app: core never imports from other apps (plant, diagnosis...).
They import from core, never the other way round.
"""


class OwnedByUserMixin:
    owner_field = None          # reads: path from THIS model to the user
    owned_relations = {}        # writes: {body field: path from that object to the user}

    # ---------- READS (unchanged) ----------
    def get_queryset(self):
        if not self.owner_field:
            raise NotImplementedError(
                f"{type(self).__name__} must set owner_field (e.g. 'user' or 'plant__user')."
            )
        queryset = super().get_queryset()
        return queryset.filter(**{self.owner_field: self.request.user})

    # ---------- WRITES (new) ----------
    def check_owned_relations(self, serializer):
        for field, path in self.owned_relations.items():
            related = serializer.validated_data.get(field)    # the object the client chose
            if related is None:                               # not sent / null → nothing to check
                continue
            owner = self.follow_path(related, path)           # e.g. related.plant.user
            if owner != self.request.user:
                raise PermissionDenied(f"You can only use your own {field}.")

    @staticmethod
    def follow_path(obj, path):
        for attr in path.split('__'):                         # 'plant__user' → ['plant', 'user']
            obj = getattr(obj, attr)                          # obj.plant, then .user
        return obj

    def perform_create(self, serializer):
        self.check_owned_relations(serializer)
        serializer.save()

    def perform_update(self, serializer):
        self.check_owned_relations(serializer)
        serializer.save()
