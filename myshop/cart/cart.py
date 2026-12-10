from decimal import Decimal, ROUND_HALF_UP
from django.conf import settings
from shop.models import Product
from coupons.models import Coupon


class Cart:
    def __init__(self, request):
        """ Инициализация корзины пользователя """
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart
        self.coupon_id = self.session.get('coupon_id')

    def __iter__(self):
        """ Итерация по товарам в корзине """
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()
        for product in products:
            cart[str(product.id)]['product'] = product
        for item in cart.values():
            if 'product' not in item:
                continue
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        """ Получение общего количества товаров в корзине """
        return sum(item['quantity'] for item in self.cart.values())

    def add(self, product, quantity=1, override_quantity=False):
        """ Добавление товара в корзину или обновление количества """
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0, 'price': str(product.price)}
        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity
        self.save()

    def save(self):
        """ Сохранение корзины пользователя """
        self.session.modified = True

    def remove(self, product):
        """ Удаление товара из корзины """
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def get_total_price(self):
        """ Получение общей стоимости товаров в корзине """
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        """ Очистка корзины пользователя """
        del self.session[settings.CART_SESSION_ID]
        self.save()

    @property
    def coupon(self):
        """ Получение купона из корзины """
        if self.coupon_id:
            try:
                return Coupon.objects.get(id=self.coupon_id)
            except Coupon.DoesNotExist:
                pass
        return None

    def get_discount(self):
        """ Получение скидки из купона """
        if self.coupon:
            discount = self.get_total_price() * Decimal(self.coupon.discount) / Decimal(100)
            return discount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return Decimal('0')

    def get_total_price_after_discount(self):
        """ Получение общей стоимости товаров в корзине после применения скидки """
        return self.get_total_price() - self.get_discount()
