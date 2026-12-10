from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Coupon(models.Model):
    code = models.CharField('Код', max_length=50, unique=True)
    valid_from = models.DateTimeField('Валиден с')
    valid_to = models.DateTimeField('Валиден до')
    discount = models.IntegerField(
        'Скидка',
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Процент скидки'
    )
    active = models.BooleanField('Активен')

    class Meta:
        verbose_name = 'Купон'
        verbose_name_plural = 'Купоны'
        ordering = ['-valid_from', '-valid_to']

    def __str__(self):
        return self.code
