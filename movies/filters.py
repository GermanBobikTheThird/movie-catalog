from django_filters import rest_framework as filters
from .models import Media


class NumberInFilter(filters.BaseInFilter, filters.NumberFilter):
    pass


class MediaFilter(filters.FilterSet):
    min_year = filters.NumberFilter(field_name="year", lookup_expr="gte")
    max_year = filters.NumberFilter(field_name="year", lookup_expr="lte")

    genres = NumberInFilter(field_name="genres__id", lookup_expr="in")
    exclude_genres = NumberInFilter(
        field_name="genres__id", lookup_expr="in", exclude=True
    )

    countries = NumberInFilter(field_name="countries__id", lookup_expr="in")
    exclude_countries = NumberInFilter(
        field_name="countries__id", lookup_expr="in", exclude=True
    )

    media_type = NumberInFilter(field_name="media_type__id", lookup_expr="in")
    exclude_media_type = NumberInFilter(
        field_name="media_type__id", lookup_expr="in", exclude=True
    )

    class Meta:
        model = Media
        fields = [
            "min_year",
            "max_year",
            "genres",
            "exclude_genres",
            "countries",
            "exclude_countries",
            "media_type",
            "exclude_media_type",
        ]
