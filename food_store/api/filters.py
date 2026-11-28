import django_filters

from catalog.models import Product


class ProductFilter(django_filters.FilterSet):
    """Фильтр для товаров."""

    category = django_filters.NumberFilter(
        field_name='subcategory__category__id',
        lookup_expr='exact',
    )
    subcategory = django_filters.NumberFilter(
        field_name='subcategory__id',
        lookup_expr='exact',
    )
    min_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
    )
    max_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
    )
    name = django_filters.CharFilter(
        lookup_expr='istartswith',
    )

    class Meta:
        model = Product
        fields = ['category', 'subcategory', 'min_price', 'max_price', 'name']
