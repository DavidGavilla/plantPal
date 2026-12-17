import django_filters

# FIX: `.models` with the dot = "models.py of THIS app". Without it Python
# looks for a top-level module called `models` and crashes.
from .models import Schedule


# FIX: `FilterSet` (the class), not `filterset` (the module). You can only
# inherit from a class.
class ScheduleFilter(django_filters.FilterSet):
    # FIX: removed `date_added = DateFilter(...)` from inside Meta. Declared
    # filters go in the class body, not in Meta (there it was ignored), and the
    # dict below already creates the date filters.
    class Meta:
        model = Schedule
        fields = {
            # date_added is a DateField (no time), so `exact` works: ?date_added=2026-12-15
            'date_added': ['exact', 'gte', 'lte'],         # ?date_added__gte=2026-01-01&date_added__lte=2026-12-31
            'plant__name': ['iexact', 'icontains'],        # ?plant__name__icontains=ficus
            'plant__scientific_name': ['iexact', 'icontains'],
        }
