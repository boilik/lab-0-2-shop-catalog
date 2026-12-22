from decimal import Decimal

from rest_framework.test import APITestCase

from accounts.models import User
from catalog.models import Category, Product

from .models import Order

ORDER_DATA = {"full_name": "Анна Смирнова", "phone": "+7 913 000-00-00", "address": "Новосибирск"}


class ShopApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(name="Мониторы", slug="monitors")
        cls.product = Product.objects.create(
            category=category, name="Монитор", slug="monitor", price=Decimal("10000"), stock=5
        )
        Product.objects.create(
            category=category, name="Скрытый", slug="hidden", price=1, is_active=False
        )
        cls.buyer = User.objects.create_user("anna", password="test-pass-123")
        cls.other = User.objects.create_user("boris", password="test-pass-123")

    def order(self, quantity):
        data = {**ORDER_DATA, "items": [{"product_id": self.product.pk, "quantity": quantity}]}
        return self.client.post("/api/orders/", data, format="json")

    def test_catalog_is_public_and_hides_inactive(self):
        response = self.client.get("/api/catalog/products/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([p["title"] for p in response.data["results"]], ["Монитор"])
        self.assertEqual(response.data["results"][0]["price"], 10000)

    def test_token_and_me(self):
        response = self.client.post(
            "/api/auth/token/", {"username": "anna", "password": "test-pass-123"}
        )
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        self.assertEqual(self.client.get("/api/auth/me/").data["username"], "anna")

    def test_register_validates_password(self):
        response = self.client.post(
            "/api/auth/register/", {"username": "ivan", "password": "123"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)

    def test_orders_require_authentication(self):
        self.assertEqual(self.order(1).status_code, 401)

    def test_order_uses_price_from_database_and_decreases_stock(self):
        self.client.force_authenticate(self.buyer)
        data = {
            **ORDER_DATA,
            "items": [{"product_id": self.product.pk, "quantity": 2, "price": 1}],
        }
        response = self.client.post("/api/orders/", data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total_price"], 20000)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_out_of_stock_returns_400_and_creates_nothing(self):
        self.client.force_authenticate(self.buyer)
        response = self.order(6)
        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)
        self.assertFalse(Order.objects.exists())

    def test_user_sees_only_own_orders(self):
        self.client.force_authenticate(self.buyer)
        order_id = self.order(1).data["id"]
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get("/api/orders/").data, [])
        self.assertEqual(self.client.get(f"/api/orders/{order_id}/").status_code, 404)

    def test_cancel_returns_stock_only_once(self):
        self.client.force_authenticate(self.buyer)
        url = f"/api/orders/{self.order(2).data['id']}/cancel/"
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.force_authenticate(self.buyer)
        result = self.client.post(url)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["status"], Order.Status.CANCELLED)
        self.assertEqual(self.client.post(url).status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_edit_profile(self):
        self.client.force_authenticate(self.buyer)
        result = self.client.patch("/api/auth/me/", {
            "first_name": "Анна", "last_name": "Смирнова",
            "email": "anna@example.com", "username": "other",
        }, format="json")
        self.assertEqual(result.status_code, 200)
        self.buyer.refresh_from_db()
        self.assertEqual(self.buyer.first_name, "Анна")
        self.assertEqual(self.buyer.username, "anna")
        self.assertEqual(self.buyer.email, "anna@example.com")

    def test_server_catalog_pages_and_search(self):
        for index in range(8):
            Product.objects.create(
                category=self.product.category,
                name=f"Экран {index}", slug=f"screen-{index}",
                price=1000 + index, description="Матовая панель",
            )
        path = "/api/catalog/products/"
        first = self.client.get(path).data
        self.assertEqual(first["count"], 9)
        self.assertEqual(len(first["results"]), 8)
        self.assertEqual(len(self.client.get(path, {"page": 2}).data["results"]), 1)
        self.assertEqual(self.client.get(path, {"search": "монитор"}).data["count"], 1)
        self.assertEqual(self.client.get(path, {"search": "ПАНЕЛЬ"}).data["count"], 8)
        self.assertEqual(self.client.get(path, {"search": ".*"}).data["count"], 0)
        self.assertEqual(len(self.client.get("/api/catalog/categories/").data), 1)
