from rest_framework import mixins, viewsets
from django.db import transaction
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter

from .models import Order
from .services import cancel_order
from .serializers import OrderSerializer


class OrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = OrderSerializer
    lookup_value_regex = "[0-9]+"

    def get_queryset(self):
        return self.request.user.orders.prefetch_related("items__product")

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        order = self.get_queryset().select_for_update().filter(pk=pk).first()
        if order is None:
            return Response({"detail": "Заказ не найден."}, status=404)
        if order.status != Order.Status.NEW:
            return Response({"detail": "Отменить можно только новый заказ."}, status=400)
        cancel_order(order)
        return Response(self.get_serializer(order).data)


router = DefaultRouter()
router.register("orders", OrderViewSet, basename="order")

urlpatterns = router.urls
