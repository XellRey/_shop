from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from cart.cart import Cart
from orders.forms import OrderCreateForm
from orders.models import OrderItem, Order
from django.contrib import messages
from django.core.exceptions import ValidationError
from shop.models import Product

# Create your views here.

@login_required
def order_create(request):
    cart = Cart(request)
    items = list(cart)

    if not items:
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():

                    # Получаем ID всех товаров из корзины
                    product_ids = [
                        item['product'].id for item in items
                    ]

                    # Блокируем товары на время оформления заказа
                    products = Product.objects.select_for_update().filter(
                        id__in=product_ids
                    )

                    products_by_id = {
                        product.id: product for product in products
                    }

                    # Повторно проверяем наличие каждого товара
                    for item in items:
                        product_id = item['product'].id
                        quantity = item['quantity']

                        product = products_by_id.get(product_id)

                        if (
                            product is None
                            or not product.available
                            or product.stock_quantity < quantity
                        ):
                            raise ValidationError(
                                f'Недостаточно товара '
                                f'"{item["product"].name}" на складе'
                            )

                    # Создаём заказ
                    order = form.save(commit=False)
                    order.user = request.user
                    order.save()

                    order_items = []

                    for item in items:
                        product = products_by_id[item['product'].id]
                        quantity = item['quantity']

                        # Списываем товар со склада
                        product.stock_quantity -= quantity
                        product.save(
                            update_fields=['stock_quantity']
                        )

                        # Создаём позицию заказа
                        order_items.append(
                            OrderItem(
                                order=order,
                                product=product,
                                product_name=product.name,
                                price=product.price,
                                quantity=quantity,
                            )
                        )

                    OrderItem.objects.bulk_create(order_items)

                # Очищаем корзину только после успешного оформления
                cart.clear()

                return redirect(
                    'orders:order_done',
                    order_id=order.id
                )

            except ValidationError as error:
                messages.error(request, error.message)
                return redirect('cart:cart_detail')

    else:
        form = OrderCreateForm(initial={
            'full_name': request.user.get_full_name(),
            'phone': request.user.phone,
            'address': request.user.address,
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

@login_required
@require_POST
def order_cancel(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.cancel():
        messages.success(request, f'Заказ №{order.id} отменён')
    else:
        messages.error(request, f'Заказ №{order.id} уже нельзя отменить')
    return redirect('orders:order_list')
