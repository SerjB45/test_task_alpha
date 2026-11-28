from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    ProductViewSet,
    SubCategoryViewSet,
    UserCreateViewSet,
)
from .views.cart import CartAPIView, CartItemDetailAPIView

router = DefaultRouter()
router.register(r'users', UserCreateViewSet, basename='users')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'subcategories', SubCategoryViewSet, basename='subcategory')
router.register(r'products', ProductViewSet, basename='product')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('djoser.urls.authtoken')),
    path('cart/', CartAPIView.as_view(), name='cart'),
    path(
        'cart/items/<int:pk>/',
        CartItemDetailAPIView.as_view(),
        name='cart-item'
    ),
]
