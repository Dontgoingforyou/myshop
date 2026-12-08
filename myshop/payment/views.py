from uuid import uuid4

from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from yookassa import Configuration, Payment

from orders.models import Order

Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY


def payment_process(request):
    order_id = request.session.get('order_id')
    if not order_id:
        return redirect('shop:product_list')
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        payment = Payment.create({
            'amount': {
                'value': f'{order.get_total_cost():.2f}',
                'currency': 'RUB',
            },
            'capture': True,
            'confirmation': {
                'type': 'redirect',
                'return_url': request.build_absolute_uri(reverse('payment:completed')),
            },
            'description': f'Заказ {order.id}',
            'metadata': {'order_id': str(order.id)},
        }, uuid4())
        return redirect(payment.confirmation.confirmation_url)
    return render(request, 'payment/process.html', {'order': order})


def payment_completed(request):
    return render(request, 'payment/completed.html')


def payment_canceled(request):
    return render(request, 'payment/canceled.html')
