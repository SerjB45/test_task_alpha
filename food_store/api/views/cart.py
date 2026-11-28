from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.mixins import OwnershipCheckMixin
from cart.models import CartItem
from ..serializers.cart import (
    CartSerializer,
    CartItemQuantitySerializer,
    CartItemSerializer,
    CartItemWriteSerializer,
)


class CartAPIView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CartSerializer
    http_method_names = ('get', 'post', 'delete')

    @extend_schema(tags=['cart'], responses=CartSerializer)
    def get(self, request):
        items = CartItem.objects.filter(
            user=request.user
        ).select_related('product').order_by('id')
        summary = CartItem.objects.summary_for_user(request.user)
        return Response({
            'items': CartItemSerializer(items, many=True).data,
            'total_quantity': summary['total_quantity'] or 0,
            'total_price': summary['total_price'] or 0,
        })

    @extend_schema(
        tags=['cart'],
        request=CartItemWriteSerializer,
        responses=CartItemSerializer,
    )
    def post(self, request):
        serializer = CartItemWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = CartItem.objects.add_product(
            user=request.user,
            **serializer.validated_data,
        )
        return Response(
            CartItemSerializer(item).data,
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        tags=['cart'],
        request=None,
        responses={status.HTTP_204_NO_CONTENT: None}
    )
    def delete(self, request):
        CartItem.objects.for_user(request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartItemDetailAPIView(OwnershipCheckMixin, APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CartItemSerializer
    http_method_names = ('patch', 'delete')

    @extend_schema(
        tags=['cart'],
        request=CartItemQuantitySerializer,
        responses=CartItemSerializer,
    )
    def patch(self, request, pk):
        item = self.get_owned_object(CartItem)
        serializer = CartItemQuantitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.quantity = serializer.validated_data['quantity']
        item.save(update_fields=('quantity',))
        return Response(CartItemSerializer(item).data)

    @extend_schema(
        tags=['cart'],
        request=None,
        responses={status.HTTP_204_NO_CONTENT: None}
    )
    def delete(self, request, pk):
        item = self.get_owned_object(CartItem)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
