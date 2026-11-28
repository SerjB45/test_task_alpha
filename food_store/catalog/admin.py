from django.contrib import admin

from .models import Category, Product, SubCategory


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'image')
    list_filter = ('name',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'category', 'image')
    list_filter = ('category', 'name')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'slug', 'subcategory',
        'category', 'price',
        'image_small', 'image_medium', 'image_large'
    )
    list_filter = ('subcategory__category', 'subcategory')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(
        ordering='subcategory__category__name',
        description='Категория'
    )
    def category(self, obj):
        return obj.subcategory.category.name
