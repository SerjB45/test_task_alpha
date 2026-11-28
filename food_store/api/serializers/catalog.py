from rest_framework import serializers

from catalog.models import Category, Product, SubCategory

from ..fields import ProductImageField, ProductImagesField


class SubCategorySerializer(serializers.ModelSerializer):
    image = ProductImageField()

    class Meta:
        model = SubCategory
        fields = ('id', 'category', 'name', 'slug', 'image')


class NestedSubCategorySerializer(serializers.ModelSerializer):
    image = ProductImageField()

    class Meta:
        model = SubCategory
        fields = ('id', 'name', 'slug', 'image')


class CategorySerializer(serializers.ModelSerializer):
    image = ProductImageField()
    subcategories = NestedSubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'image', 'subcategories')


class CategoryReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug')


class SubCategoryReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubCategory
        fields = ('id', 'name', 'slug')


class ProductSerializer(serializers.ModelSerializer):
    category = CategoryReferenceSerializer(
        source='subcategory.category',
        read_only=True,
    )
    subcategory = SubCategoryReferenceSerializer(read_only=True)
    images = ProductImagesField()

    class Meta:
        model = Product
        fields = (
            'id',
            'name',
            'slug',
            'category',
            'subcategory',
            'price',
            'images',
        )


class ProductWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ('id', 'subcategory', 'name', 'slug', 'image', 'price')
        read_only_fields = ('id',)

    def to_representation(self, instance):
        """Возвращает ответ в формате ProductSerializer (read format)."""
        return ProductSerializer(instance, context=self.context).data
