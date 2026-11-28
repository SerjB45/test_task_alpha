from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from cart.models import CartItem
from catalog.models import Category, Product, SubCategory

User = get_user_model()


class CategoryListApiTests(TestCase):
    def test_categories_include_subcategories_and_are_paginated(self):
        vegetables = Category.objects.create(
            name='Овощи',
            slug='vegetables',
        )
        SubCategory.objects.create(
            category=vegetables,
            name='Томаты',
            slug='tomatoes',
        )
        response = self.client.get(reverse('category-list'))

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['count'], 1)
        self.assertIsNone(payload['next'])
        self.assertIsNone(payload['previous'])
        self.assertEqual(len(payload['results']), 1)

        vegetables_data = next(
            item for item in payload['results']
            if item['slug'] == 'vegetables'
        )
        self.assertEqual(
            vegetables_data['subcategories'],
            [{
                'id': vegetables.subcategories.get().id,
                'name': 'Томаты',
                'slug': 'tomatoes',
                'image': None,
            }],
        )

    def test_categories_can_be_retrieved_from_second_page(self):
        for number in range(11):
            Category.objects.create(
                name=f'Категория {number:02}',
                slug=f'category-{number}',
            )

        response = self.client.get(
            reverse('category-list'),
            {'page': 2, 'limit': 10},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload['results']), 1)
        self.assertIsNone(payload['next'])
        self.assertIsNotNone(payload['previous'])

    def test_categories_and_nested_subcategories_are_ordered_by_id(self):
        first = Category.objects.create(name='Ягоды', slug='berries')
        second = Category.objects.create(name='Овощи', slug='vegetables')
        first_subcategory = SubCategory.objects.create(
            category=first,
            name='Черника',
            slug='blueberries',
        )
        second_subcategory = SubCategory.objects.create(
            category=first,
            name='Арбуз',
            slug='watermelon',
        )
        SubCategory.objects.create(
            category=second,
            name='Томаты',
            slug='tomatoes',
        )

        response = self.client.get(reverse('category-list'), {'limit': 10})

        self.assertEqual(response.status_code, 200)
        results = response.json()['results']
        self.assertEqual(
            [item['id'] for item in results],
            [first.id, second.id],
        )
        self.assertEqual(
            [item['id'] for item in results[0]['subcategories']],
            [first_subcategory.id, second_subcategory.id],
        )

    def test_subcategories_are_ordered_by_id(self):
        category = Category.objects.create(
            name='Ягоды',
            slug='berries',
        )
        first = SubCategory.objects.create(
            category=category,
            name='Черника',
            slug='blueberries',
        )
        second = SubCategory.objects.create(
            category=category,
            name='Арбуз',
            slug='watermelon',
        )

        response = self.client.get(
            reverse('subcategory-list'),
            {'limit': 10},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item['id'] for item in response.json()['results']],
            [first.id, second.id],
        )


class ProductListApiTests(TestCase):
    def test_products_include_relations_price(self):
        category = Category.objects.create(
            name='Овощи',
            slug='vegetables',
        )
        subcategory = SubCategory.objects.create(
            category=category,
            name='Томаты',
            slug='tomatoes',
        )
        Product.objects.create(
            subcategory=subcategory,
            name='Томат',
            slug='tomato',
            price='12.50',
        )

        response = self.client.get(reverse('product-list'))

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['count'], 1)
        product_data = payload['results'][0]
        self.assertEqual(product_data['name'], 'Томат')
        self.assertEqual(product_data['slug'], 'tomato')
        self.assertEqual(product_data['price'], '12.50')
        self.assertEqual(product_data['category']['name'], 'Овощи')
        self.assertEqual(product_data['subcategory']['name'], 'Томаты')

    def test_products_are_paginated(self):
        category = Category.objects.create(
            name='Овощи',
            slug='vegetables',
        )
        subcategory = SubCategory.objects.create(
            category=category,
            name='Томаты',
            slug='tomatoes',
        )
        for number in range(11):
            Product.objects.create(
                subcategory=subcategory,
                name=f'Томат {number:02}',
                slug=f'tomato-{number}',
                price='1.00',
            )

        response = self.client.get(
            reverse('product-list'),
            {'page': 2, 'limit': 10},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['count'], 11)
        self.assertEqual(len(payload['results']), 1)
        self.assertIsNone(payload['next'])
        self.assertIsNotNone(payload['previous'])

    def test_products_are_ordered_by_id(self):
        category = Category.objects.create(
            name='Овощи',
            slug='vegetables',
        )
        subcategory = SubCategory.objects.create(
            category=category,
            name='Томаты',
            slug='tomatoes',
        )
        first = Product.objects.create(
            subcategory=subcategory,
            name='Яблоко',
            slug='apple',
            price='1.00',
        )
        second = Product.objects.create(
            subcategory=subcategory,
            name='Банан',
            slug='banana',
            price='2.00',
        )

        response = self.client.get(reverse('product-list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item['slug'] for item in response.json()['results']],
            [first.slug, second.slug],
        )


class CatalogPermissionApiTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Овощи',
            slug='vegetables',
        )
        self.subcategory = SubCategory.objects.create(
            category=self.category,
            name='Томаты',
            slug='tomatoes',
        )
        self.product = Product.objects.create(
            subcategory=self.subcategory,
            name='Томат',
            slug='tomato',
            price='12.50',
        )
        self.regular_user = User.objects.create_user(
            phone_number='+79990000011',
            password='user-password',
        )
        self.admin_user = User.objects.create_superuser(
            username='catalog-admin',
            password='admin-password',
        )

    def test_catalog_is_readable_but_writes_require_admin(self):
        client = APIClient()
        for url in (
            reverse('category-list'),
            reverse('subcategory-list'),
            reverse('product-list'),
        ):
            self.assertEqual(client.get(url).status_code, 200)

        client.force_authenticate(self.regular_user)
        denied_writes = (
            client.post(
                reverse('category-list'),
                {'name': 'Фрукты', 'slug': 'fruits'},
                format='json',
            ),
            client.patch(
                reverse('category-detail', args=(self.category.pk,)),
                {'name': 'Измененные овощи'},
                format='json',
            ),
            client.delete(
                reverse('category-detail', args=(self.category.pk,)),
            ),
            client.post(
                reverse('subcategory-list'),
                {
                    'category': self.category.pk,
                    'name': 'Огурцы',
                    'slug': 'cucumbers',
                },
                format='json',
            ),
            client.post(
                reverse('product-list'),
                {
                    'subcategory': self.subcategory.pk,
                    'name': 'Огурец',
                    'slug': 'cucumber',
                    'price': '10.00',
                },
                format='json',
            ),
        )
        self.assertTrue(
            all(response.status_code == 403 for response in denied_writes)
        )

    def test_admin_can_create_update_and_delete_catalog_objects(self):
        client = APIClient()
        client.force_authenticate(self.admin_user)

        category_response = client.post(
            reverse('category-list'),
            {'name': 'Фрукты', 'slug': 'fruits'},
            format='json',
        )
        self.assertEqual(category_response.status_code, 201)
        category_id = category_response.json()['id']

        subcategory_response = client.post(
            reverse('subcategory-list'),
            {
                'category': category_id,
                'name': 'Яблоки',
                'slug': 'apples',
            },
            format='json',
        )
        self.assertEqual(subcategory_response.status_code, 201)
        subcategory_id = subcategory_response.json()['id']

        product_response = client.post(
            reverse('product-list'),
            {
                'subcategory': subcategory_id,
                'name': 'Яблоко',
                'slug': 'apple',
                'price': '10.00',
            },
            format='json',
        )
        self.assertEqual(product_response.status_code, 201)
        product_id = product_response.json()['id']

        category_detail = reverse('category-detail', args=(category_id,))
        self.assertEqual(
            client.patch(
                category_detail,
                {'name': 'Фрукты свежие'},
                format='json',
            ).status_code,
            200,
        )
        self.assertEqual(
            client.patch(
                reverse('subcategory-detail', args=(subcategory_id,)),
                {'name': 'Яблоки свежие'},
                format='json',
            ).status_code,
            200,
        )
        self.assertEqual(
            client.patch(
                reverse('product-detail', args=(product_id,)),
                {'price': '11.00'},
                format='json',
            ).status_code,
            200,
        )
        self.assertEqual(
            client.delete(
                reverse('product-detail', args=(product_id,)),
            ).status_code,
            204,
        )
        self.assertEqual(
            client.delete(
                reverse('subcategory-detail', args=(subcategory_id,)),
            ).status_code,
            204,
        )
        self.assertEqual(client.delete(category_detail).status_code, 204)

    def test_put_is_not_allowed_for_catalog_or_cart_items(self):
        client = APIClient()
        client.force_authenticate(self.admin_user)
        cart_item = CartItem.objects.create(
            user=self.admin_user,
            product=self.product,
        )

        put_requests = (
            client.put(
                reverse('category-detail', args=(self.category.pk,)),
                {'name': 'Овощи'},
                format='json',
            ),
            client.put(
                reverse('subcategory-detail', args=(self.subcategory.pk,)),
                {'name': 'Томаты'},
                format='json',
            ),
            client.put(
                reverse('product-detail', args=(self.product.pk,)),
                {'name': 'Томат'},
                format='json',
            ),
            client.put(
                f'/api/v1/cart/items/{cart_item.pk}/',
                {'quantity': 2},
                format='json',
            ),
        )

        self.assertTrue(all(response.status_code ==
                        405 for response in put_requests))

    def test_cart_items_are_ordered_by_id(self):
        second_product = Product.objects.create(
            subcategory=self.subcategory,
            name='Абрикос',
            slug='apricot',
            price='2.00',
        )
        first_item = CartItem.objects.create(
            user=self.regular_user,
            product=second_product,
        )
        second_item = CartItem.objects.create(
            user=self.regular_user,
            product=self.product,
        )
        client = APIClient()
        client.force_authenticate(self.regular_user)

        response = client.get(reverse('cart'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item['id'] for item in response.json()['items']],
            [first_item.id, second_item.id],
        )
