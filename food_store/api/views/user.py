from django.contrib.auth import get_user_model
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from ..serializers.user import FoodStoreUserCreateSerializer


class UserCreateViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    tag = 'users'
    queryset = get_user_model().objects.all()
    serializer_class = FoodStoreUserCreateSerializer
    permission_classes = (AllowAny,)
    pagination_class = None
    http_method_names = ('get', 'post')

    @action(
        detail=False,
        methods=('get',),
        permission_classes=(IsAuthenticated,),
        url_path='me',
        tag='users',
    )
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
