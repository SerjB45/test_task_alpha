from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter

from catalog.models import Category, Product, SubCategory

from ..filters import ProductFilter
from ..paginations import CustomCommonPagination
from ..permissions import IsAdminOrReadOnly
from ..serializers.catalog import (
    CategorySerializer,
    ProductSerializer,
    ProductWriteSerializer,
    SubCategorySerializer,
)


class CatalogModelViewSet(viewsets.ModelViewSet):
    http_method_names = ('get', 'post', 'patch', 'delete')
    pagination_class = CustomCommonPagination
    permission_classes = (IsAdminOrReadOnly,)


class CategoryViewSet(CatalogModelViewSet):
    tag = 'categories'
    queryset = Category.objects.prefetch_related(
        Prefetch(
            'subcategories',
            queryset=SubCategory.objects.order_by('id'),
        ),
    ).order_by('id')
    serializer_class = CategorySerializer


class SubCategoryViewSet(CatalogModelViewSet):
    tag = 'subcategories'
    queryset = SubCategory.objects.select_related(
        'category',
    ).order_by('id')
    serializer_class = SubCategorySerializer


class ProductViewSet(CatalogModelViewSet):
    tag = 'products'
    queryset = Product.objects.select_related(
        'subcategory',
        'subcategory__category',
    ).order_by('id')
    serializer_class = ProductSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter)
    filterset_class = ProductFilter
    ordering_fields = ('price', 'name', 'id')
    ordering = ('id',)

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return ProductSerializer
        return ProductWriteSerializer
