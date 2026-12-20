# Учебный магазин

Каталог компьютерной техники на Django и SQLite. Покупатель может открыть категорию, найти товар по названию или описанию, выбрать порядок сортировки и посмотреть цену и остаток. Через админку можно менять цены, загружать фотографии и скрывать товары.

## Запуск в PowerShell

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_catalog
python manage.py runserver
```

[Витрина](http://127.0.0.1:8000/) и [админка](http://127.0.0.1:8000/admin/). Команда seed_catalog создаёт пять категорий и 20 товаров. Повторный запуск сохраняет внесённые изменения. Загруженные фото хранятся локально в media/products/. У товаров без фото отображается заглушка.

Для проверки выполните `python manage.py test catalog`. Проект учебный. При перезапуске процесса меняется ключ Django, поэтому в админку потребуется войти заново.
