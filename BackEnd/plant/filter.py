from django_filters import filterset

class plantFilter(filterset.FilterSet):
    class Meta:
        fields= {
            'name': ['iexact', 'icontains'],
            'cientific_name': ['iexact', 'icontains'],
            'Date_added': ['gt','lt'],
        }