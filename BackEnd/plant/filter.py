from django_filters import FilterSet

from .models import Plant


class PlantFilter(FilterSet):
    class Meta:
        # Without `model`, django-filter ignores the `fields` dict and builds no filters.
        model = Plant
        fields = {
            'name': ['iexact', 'icontains'],
            'scientific_name': ['iexact', 'icontains'],
            'date_added': ['gt', 'lt'],
        }
