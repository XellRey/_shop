from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from cart.cart import Cart
from orders.forms import OrderCreateForm
from orders.models import OrderItem, Order


# Create your views here.

@login_required

def order_create(request):
    cart = Cart(request)
    items = list(cart)
    if not items:
        return redirect('cart:detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.save()
                OrderItem.objects.bulk_create([
                    OrderItem(
                        order=order,
                        product=item['product'],
                        product_name=item['product'].name,
                        price=item['price'],
                        quantity=item['quantity'],
                    )
                    for item in items
                ])
            cart.clear()
            return redirect('orders:done', order_id=order.id)
    else:
        form = OrderCreateForm(initial={
            'full_name': request.user.get_full_name(),
            'phone': request.user.phone,
        })

    total = sum(item['total_price'] for item in items)

    data = {
        'form': form,
        'total': total,
        'items': items,
    }
    return render(request, 'orders/create.html', data)


@login_required
def order_done(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/done.html', {'order': order})

@login_required
def order_list(request):
    orders = (
        Order.objects.filter(user=request.user).prefetch_related('items')
    )
    return render(request, 'orders/list.html', {'orders': orders})