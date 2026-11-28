from rest_framework import serializers


class ProductImageField(serializers.ImageField):
    """Поле для изображения товара с абсолютным URL."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('required', False)
        kwargs.setdefault('allow_null', True)
        super().__init__(*args, **kwargs)

    def to_representation(self, value):
        if not value:
            return None
        request = self.context.get('request')
        url = value.url
        if request is not None:
            url = request.build_absolute_uri(url)
        return url


class ProductImagesField(serializers.Field):
    """Поле для трёх вариантов изображения товара."""

    def get_attribute(self, instance):
        return instance

    def to_representation(self, obj):
        images = []
        for attr in ('image_small', 'image_medium', 'image_large'):
            img = getattr(obj, attr)
            if img:
                request = self.context.get('request')
                url = img.url
                if request is not None:
                    url = request.build_absolute_uri(url)
                images.append(url)
        return images
