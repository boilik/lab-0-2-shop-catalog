from decimal import Decimal

from django.core.management.base import BaseCommand

from catalog.models import Category, Product

# (название категории, slug): [(название товара, slug, цена, остаток), ...]
CATALOG = {
    ("Ноутбуки", "laptops"): [
        ("Ноутбук 14\" Core i3 / 8 ГБ / 256 ГБ", "laptop-14-i3", "38990", 12),
        ("Ноутбук 15,6\" Core i5 / 16 ГБ / 512 ГБ", "laptop-15-i5", "61990", 7),
        ("Ноутбук 16\" Core i7 / 32 ГБ / 1 ТБ", "laptop-16-i7", "104990", 3),
        ("Ноутбук 13\" для учёбы / 8 ГБ / 128 ГБ", "laptop-13-edu", "27490", 0),
    ],
    ("Мониторы", "monitors"): [
        ("Монитор 24\" IPS Full HD", "monitor-24-fhd", "12990", 15),
        ("Монитор 27\" IPS 2K", "monitor-27-2k", "21990", 9),
        ("Монитор 32\" VA 4K", "monitor-32-4k", "34990", 4),
        ("Монитор 22\" офисный", "monitor-22-office", "8990", 20),
    ],
    ("Клавиатуры и мыши", "input"): [
        ("Клавиатура проводная офисная", "keyboard-office", "990", 50),
        ("Клавиатура механическая", "keyboard-mechanical", "5490", 11),
        ("Мышь беспроводная", "mouse-wireless", "1290", 40),
        ("Комплект клавиатура + мышь", "keyboard-mouse-set", "2190", 25),
    ],
    ("Накопители", "storage"): [
        ("SSD 512 ГБ M.2 NVMe", "ssd-512-nvme", "4290", 30),
        ("SSD 1 ТБ M.2 NVMe", "ssd-1tb-nvme", "7490", 18),
        ("Внешний диск 2 ТБ", "hdd-external-2tb", "6990", 6),
        ("Флешка 64 ГБ USB 3.2", "usb-flash-64", "690", 100),
    ],
    ("Сетевое оборудование", "network"): [
        ("Wi-Fi роутер двухдиапазонный", "router-dual-band", "3990", 14),
        ("Коммутатор 8 портов 1 Гбит/с", "switch-8-port", "2490", 10),
        ("Сетевой кабель 5 м", "patch-cord-5m", "290", 200),
        ("Wi-Fi адаптер USB", "wifi-usb-adapter", "990", 0),
    ],
}


class Command(BaseCommand):
    help = "Заполняет каталог демонстрационными категориями и товарами"

    def handle(self, *args, **options):
        created = 0
        for (category_name, category_slug), products in CATALOG.items():
            category, _ = Category.objects.get_or_create(
                slug=category_slug, defaults={"name": category_name}
            )
            for name, slug, price, stock in products:
                _, is_new = Product.objects.get_or_create(
                    slug=slug,
                    defaults={
                        "category": category,
                        "name": name,
                        "price": Decimal(price),
                        "stock": stock,
                        "description": "Учебный товар. Описание заполняется в admin panel.",
                    },
                )
                created += is_new
        self.stdout.write(self.style.SUCCESS(f"Готово. Новых товаров: {created}"))
