from django.db import models
from decimal import Decimal
from django.conf import settings
from shop.models import Product
from django.utils import timezone
# Create your models here.

class Order(models.Model):
    class Status(models.TextChoices):
        CREATED = 'CREATED'
        PAID = 'PAID'
        SHIPPED = 'SHIPPED'
        DONE = 'DONE'
        CANCELED = 'CANCELED'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                             null=True, related_name='orders', verbose_name='Покупатель')
    full_name = models.CharField(max_length=100, verbose_name='Фамилия, Имя')
    phone = models.CharField(max_length=20)
    address = models.CharField('адресс доставки', max_length=255)
    comment = models.TextField('комментарий', blank=True)
    status = models.CharField('статус',max_length=20, choices=Status.choices, default=Status.CREATED)
    created_at = models.DateTimeField('создан', auto_now_add=True)
    updated_at = models.DateTimeField('обновлен',auto_now=True)

    class Meta:
        verbose_name = 'заказ'
        verbose_name_plural = 'заказы'
        ordering = ['-created_at',]

    def __str__(self):
        return f'Заказ №{self.pk}'

    def get_total_cost(self):
        return sum((item.get_cost() for item in self.items.all()), Decimal('0'))

    def cancel(self):
        cancel = Order.objects.filter(pk=self.pk, status=self.Status.CREATED).update(status=self.Status.CANCELED,
                                                                                 updated_at=timezone.now())
        if cancel:
            self.status = self.Status.CANCELED
        return bool(cancel)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name='заказ')
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.SET_NULL,
                              null=True, verbose_name='товар')
    product_name = models.CharField('название', max_length=200)
    price = models.DecimalField('цена', max_digits=10, decimal_places=2)
    quantity = models.PositiveBigIntegerField('количество', default=1)

    class Meta:
        verbose_name = ''
        verbose_name_plural = ''

    def __str__(self):
        return f'{self.product.name} x {self.quantity}'

    def get_cost(self):
        return self.price * self.quantity
