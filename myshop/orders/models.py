from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from decimal import Decimal, ROUND_HALF_UP
from shop.models import Product
from coupons.models import Coupon


class Order(models.Model):
    first_name = models.CharField('Имя', max_length=50)
    last_name = models.CharField('Фамилия', max_length=50)
    email = models.EmailField()
    address = models.CharField('Адрес', max_length=250)
    postal_code = models.CharField('Почтовый индекс', max_length=20)
    city = models.CharField('Город', max_length=100)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    paid = models.BooleanField('Оплачен', default=False)
    yookassa_id = models.CharField('Номер платежа', max_length=250, blank=True)
    coupon = models.ForeignKey(
        Coupon,
        related_name='orders',
        verbose_name='Купон',
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )
    discount = models.IntegerField(
        'Скидка',
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Процент скидки',
    )

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f'Заказ {self.id}'

    def get_total_cost(self):
        total_cost = self.get_total_cost_before_discount()
        return total_cost - self.get_discount()

    def get_total_cost_before_discount(self):
        return sum(item.get_cost() for item in self.items.all())

    def get_discount(self):
        if self.discount:
            discount = self.get_total_cost_before_discount() * Decimal(self.discount) / Decimal(100)
            return discount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return Decimal(0)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', verbose_name='Заказ', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='order_items', verbose_name='Товар', on_delete=models.CASCADE)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('Количество', default=1)

    class Meta:
        verbose_name = 'Товар в заказе'
        verbose_name_plural = 'Товары в заказе'
        indexes = [
            models.Index(fields=['order']),
        ]

    def __str__(self):
        return str(self.id)

    def get_cost(self):
        return self.price * self.quantity
