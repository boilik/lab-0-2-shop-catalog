import re

from rest_framework import filters
from rest_framework.pagination import PageNumberPagination
from rest_framework import permissions, viewsets
from rest_framework.routers import DefaultRouter

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductPagination(PageNumberPagination):
    page_size = 8


class ProductSearch(filters.SearchFilter):
    def get_search_terms(self, request):
        # Экранируем текст для поиска без учёта регистра кириллицы в SQLite.
        return [re.escape(term) for term in super().get_search_terms(request)]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.filter(is_active=True).select_related("category")
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = ProductPagination
    filter_backends = [ProductSearch]
    search_fields = ["$name", "$description"]

    def get_queryset(self):
        products = super().get_queryset()
        params = self.request.query_params
        if params.get("category"):
            products = products.filter(category__name=params["category"])
        if params.get("stock") == "1":
            products = products.filter(stock__gt=0)
        ordering = {"price-asc": "price", "price-desc": "-price", "title": "name"}
        return products.order_by(ordering.get(params.get("sort"), "name"), "pk")


router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)

urlpatterns = router.urls
