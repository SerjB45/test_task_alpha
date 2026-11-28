from decimal import Decimal

from django.conf import settings
from django.db import models, transaction
from django.db.models import ExpressionWrapper, F, Sum


class CartItemManager(models.Manager):
    def for_user(self, user):
        return self.get_queryset().filter(user=user)

    def add_product(self, *, user, product, quantity=1):
        if quantity <= 0:
            raise ValueError(
                'Количество товара должно быть положительным'
            )

        with transaction.atomic():
            item, created = self.get_or_create(
                user=user,
                product=product,
                defaults={'quantity': quantity},
            )
            if not created:
                self.filter(pk=item.pk).update(
                    quantity=F('quantity') + quantity,
                )
                item.refresh_from_db(fields=('quantity',))

        return item

    def summary_for_user(self, user):
        line_total = ExpressionWrapper(
            F('quantity') * F('product__price'),
            output_field=models.DecimalField(max_digits=12, decimal_places=2),
        )
        return self.for_user(user).aggregate(
            total_quantity=Sum('quantity'),
            total_price=Sum(line_total),
        )


class CartItem(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name='Пользователь',
    )
    product = models.ForeignKey(
        'catalog.Product',
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name='Товар',
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name='Количество',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата добавления',
    )

    objects = CartItemManager()

    class Meta:
        ordering = ('created_at',)
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'product'),
                name='unique_user_cart_product',
            ),
        ]
        verbose_name = 'Корзина'
        verbose_name_plural = 'Корзины'

    @property
    def total_price(self) -> Decimal:
        """Итоговая стоимость позиции: цена товара × количество."""
        return self.product.price * self.quantity

    def __str__(self):
        return f'{self.product} × {self.quantity}'
