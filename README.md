# API магазина

ЛР № 0.8. Каталог Django, регистрация и вход по JWT, профиль покупателя, создание и отмена заказов. Веб-страницы и API используют общий сервис заказа.

## Запуск

В Python 3.14 создайте окружение командой python -m venv venv и активируйте его. Выполните по порядку:

~~~sh
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
~~~

Каталог доступен по адресу /api/catalog/products/?search=монитор&page=1. Фотографии добавляются через /admin/. Проверка — python manage.py test.

Витрина — https://github.com/boilik/lab-0-4-react-intro/tree/lab-0.8

Для локальной разработки используется SQLite. Без переменной DJANGO_SECRET_KEY при перезапуске ключ меняется и требуется новый вход. База и загруженные фото в Git не входят.
