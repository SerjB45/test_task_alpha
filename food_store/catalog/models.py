from django.core.validators import MinValueValidator
from django.db import models

from .image_processing import create_product_image_variants


class Category(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150, verbose_name='Наименование')
    slug = models.SlugField(max_length=160, unique=True)
    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        verbose_name='Изображение'
    )

    class Meta:
        ordering = ('name',)
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    id = models.AutoField(primary_key=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='subcategories',
        verbose_name='Категория',
    )
    name = models.CharField(max_length=150, verbose_name='Наименование')
    slug = models.SlugField(max_length=160, unique=True)
    image = models.ImageField(
        upload_to='subcategories/',
        blank=True,
        verbose_name='Изображение'
    )

    class Meta:
        ordering = ('name',)
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'

    def __str__(self):
        return self.name


class Product(models.Model):
    id = models.AutoField(primary_key=True)
    subcategory = models.ForeignKey(
        SubCategory,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='Подкатегория',
    )
    name = models.CharField(max_length=200, verbose_name='Наименование')
    slug = models.SlugField(max_length=220, unique=True)
    image = models.ImageField(
        upload_to='products/original/',
        blank=True,
        verbose_name='Изображение',
        help_text=(
            'Изображение, из которого будут созданы варианты разных'
            'размеров. Или можно загрузить варианты изображений вручную.'
        )
    )
    image_small = models.ImageField(
        upload_to='products/small/',
        blank=True,
        verbose_name='Изображение (маленькое)'
    )
    image_medium = models.ImageField(
        upload_to='products/medium/',
        blank=True,
        verbose_name='Изображение (среднее)'
    )
    image_large = models.ImageField(
        upload_to='products/large/',
        blank=True,
        verbose_name='Изображение (большое)'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        ordering = ('name',)
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        old_image_name = None
        if self.pk:
            old_image_name = (
                type(self).objects.filter(pk=self.pk)
                .values_list('image', flat=True)
                .first()
            )

        update_fields = kwargs.get('update_fields')
        image_is_saving = update_fields is None or 'image' in update_fields
        image_changed = bool(
            image_is_saving
            and self.image
            and (old_image_name is None or old_image_name != self.image.name)
        )

        super().save(*args, **kwargs)

        if image_changed:
            create_product_image_variants(self)
