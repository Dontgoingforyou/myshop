from cart.cart import Cart
from .forms import OrderCreateForm
from .models import OrderItem
from django.urls import reverse
from django.shortcuts import render, redirect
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
