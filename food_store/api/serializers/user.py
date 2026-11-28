from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.validators import UniqueValidator


class FoodStoreUserCreateSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        max_length=150,
        allow_blank=False,
        required=True,
        validators=[
            UniqueValidator(
                queryset=get_user_model().objects.all(),
                message='Пользователь с таким username уже существует.',
            ),
        ],
    )
    phone_number = serializers.RegexField(
        regex=r'^\+79\d{9}$',
        max_length=12,
        min_length=12,
        error_messages={
            'invalid': (
                'Введите российский мобильный номер в формате +79XXXXXXXXX, '
                'например +79991234567.'
            ),
        },
    )
    password = serializers.CharField(write_only=True)

    class Meta:
        model = get_user_model()
        fields = (
            'id',
            'phone_number',
            'password',
            'username',
            'email',
            'first_name',
            'last_name',
        )
        read_only_fields = ('id',)

    def create(self, validated_data):
        password = validated_data.pop('password')
        return get_user_model().objects.create_user(
            password=password,
            **validated_data,
        )
