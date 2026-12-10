import json
from decimal import Decimal
from uuid import uuid4

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from yookassa import Configuration, Payment
from yookassa.domain.notification import WebhookNotificationEventType, WebhookNotificationFactory

from orders.models import Order
from .tasks import payment_completed as payment_completed_task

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
        order.yookassa_id = str(payment.id)
        order.save(update_fields=['yookassa_id'])
        return redirect(payment.confirmation.confirmation_url)
    return render(request, 'payment/process.html', {'order': order})


def payment_completed(request):
    return render(request, 'payment/completed.html')


def payment_canceled(request):
    return render(request, 'payment/canceled.html')


@csrf_exempt
@require_POST
def payment_webhook(request):
    try:
        notification = WebhookNotificationFactory().create(json.loads(request.body))
    except (json.JSONDecodeError, TypeError, ValueError):
        return HttpResponse(status=400)
    if notification.event == WebhookNotificationEventType.PAYMENT_SUCCEEDED:
        try:
            payment = Payment.find_one(notification.object.id)
        except Exception:
            return HttpResponse(status=500)
        _mark_order_paid(payment)
    return HttpResponse(status=200)


def _order_id_from(payment):
    """ Номер заказа из metadata платежа ЮKassa """
    metadata = payment.metadata or {}
    if isinstance(metadata, dict):
        return metadata.get('order_id')
    return getattr(metadata, 'order_id', None)


def _mark_order_paid(payment):
    """ Отметить заказ оплаченным, если платёж успешен и сумма совпадает """
    if payment.status != 'succeeded' or payment.amount.currency != 'RUB':
        return
    try:
        order = Order.objects.get(pk=int(_order_id_from(payment)))
    except (Order.DoesNotExist, TypeError, ValueError):
        return
    if Decimal(str(payment.amount.value)) != order.get_total_cost() or order.paid:
        return
    order.paid = True
    order.save(update_fields=['paid'])
    payment_completed_task.delay(order.id)
