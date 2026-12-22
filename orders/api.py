from rest_framework import mixins, viewsets
from rest_framework.routers import DefaultRouter

from .serializers import OrderSerializer


class OrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return self.request.user.orders.prefetch_related("items__product")


router = DefaultRouter()
router.register("orders", OrderViewSet, basename="order")

urlpatterns = router.urls
