from django.db import transaction
from django.db.models import F

from catalog.models import Product

from .models import Order, OrderItem


class OutOfStockError(Exception):
    """Товара на складе меньше, чем в корзине."""


@transaction.atomic
def place_order(user, order_data, cart_lines):
    """Создаёт заказ из строк корзины и списывает товар со склада.

    order_data — словарь с полями заказа (full_name, phone, address, comment):
    из формы на сайте или из сериализатора API.

    Всё выполняется в одной транзакции: если какого-то товара не хватает,
    не сохранится ни заказ, ни его позиции, ни изменения остатков.
    """
    product_ids = [line.product.pk for line in cart_lines]
    products = Product.objects.select_for_update().in_bulk(product_ids)

    order = Order.objects.create(user=user, **order_data)

    for line in cart_lines:
        product = products[line.product.pk]
        if product.stock < line.quantity:
            raise OutOfStockError(
                f"Товара «{product.name}» на складе {product.stock} шт., "
                f"а в корзине {line.quantity}."
            )
        OrderItem.objects.create(
            order=order, product=product, price=product.price, quantity=line.quantity
        )
        Product.objects.filter(pk=product.pk).update(stock=F("stock") - line.quantity)

    return order


@transaction.atomic
def cancel_order(order):
    """Отменяет заказ и возвращает товары на склад."""
    for item in order.items.all():
        Product.objects.filter(pk=item.product_id).update(stock=F("stock") + item.quantity)
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status", "updated_at"])
