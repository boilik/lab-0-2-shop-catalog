from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class ProductSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="name")
    category = serializers.CharField(source="category.name")
    category_slug = serializers.CharField(source="category.slug")

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "category",
            "category_slug",
            "description",
            "price",
            "stock",
            "image",
        ]
