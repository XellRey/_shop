from django.db import models
from django.urls import reverse
# Create your models here.

class Category(models.Model):
    name = models.CharField('название', unique=True, max_length=100)
    slug = models.SlugField('slug', unique=True, max_length=100)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    #PROTECT - нельзя будет удалить категорию, пока в ней есть товары
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products',
                                 verbose_name="category")
    name = models.CharField('название', max_length=100)
    slug = models.SlugField('slug', unique=True, max_length=100)
    description = models.TextField('описание', blank=True)
    price = models.DecimalField('цена', max_digits=10, decimal_places=2)
    image = models.ImageField('картинка', upload_to='products/%Y/%m', blank=True)
    available = models.BooleanField('наличие', default=True)
    created_at = models.DateTimeField('создан',auto_now_add=True)
    updated_at = models.DateTimeField('обновлен',auto_now=True)
    stock_quantity = models.PositiveIntegerField('остаток', default=0)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['available', '-created_at']),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Адрес страницы товара"""
        return reverse('shop:product', args=[self.slug])
