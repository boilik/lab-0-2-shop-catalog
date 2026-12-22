from rest_framework import serializers

from cart.cart import CartLine
from catalog.models import Product

from .models import Order, OrderItem
from .services import OutOfStockError, place_order


class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField()
    title = serializers.CharField(source="product.name", read_only=True)
    quantity = serializers.IntegerField(min_value=1, max_value=99)

    class Meta:
        model = OrderItem
        fields = ["product_id", "title", "price", "quantity"]
        read_only_fields = ["price"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    total_price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "status_display",
            "full_name",
            "phone",
            "address",
            "comment",
            "created_at",
            "items",
            "total_price",
        ]
        read_only_fields = ["status", "created_at"]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Корзина пуста.")
        ids = [item["product_id"] for item in items]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError("Товар повторяется в заказе.")
        products = Product.objects.filter(is_active=True).in_bulk(ids)
        missing = sorted(set(ids) - set(products))
        if missing:
            raise serializers.ValidationError(f"Товаров с id {missing} нет в каталоге.")
        return [CartLine(products[item["product_id"]], item["quantity"]) for item in items]

    def create(self, validated_data):
        cart_lines = validated_data.pop("items")
        user = self.context["request"].user
        try:
            return place_order(user, validated_data, cart_lines)
        except OutOfStockError as error:
            raise serializers.ValidationError({"detail": str(error)})
