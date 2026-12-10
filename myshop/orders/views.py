from cart.cart import Cart
from .forms import OrderCreateForm
from .models import OrderItem, Order
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from .tasks import order_created


def order_create(request):
    cart = Cart(request)
    if request.method == 'POST' and len(cart):
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()
            for item in cart:
                OrderItem.objects.create(order=order, product=item['product'], price=item['price'], quantity=item['quantity'])
            cart.clear()
            order_created.delay(order.id)
            request.session['order_id'] = order.id
            return redirect(reverse('payment:process'))
    else:
        form = OrderCreateForm()
    return render(request, 'orders/order/create.html', {'cart': cart, 'form': form})


@staff_member_required
def admin_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'admin/detail.html', {'order': order, **admin.site.each_context(request)})
