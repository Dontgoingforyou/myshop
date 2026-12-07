from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Order


@shared_task
def order_created(order_id):
    """ Задача для отправки email уведомления при успешном оформлении заказа """
    order = Order.objects.get(id=order_id)
    subject = f'Заказ {order.id}'
    message = f'Здравствуйте, {order.first_name}!\n\nВаш заказ был успешно оформлен. Номер вашего заказа: {order.id}.'
    sent_mail = send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [order.email])
    return sent_mail
