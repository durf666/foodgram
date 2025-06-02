# Foodgram

Foodgram — это веб-приложение для публикации и поиска рецептов с возможностью добавления в избранное, составления списка покупок и подписки на авторов.

## Содержание
- [Описание](#описание)
- [Структура проекта](#структура-проекта)
- [Требования](#требования)
- [Установка и запуск](#установка-и-запуск)
- [Переменные окружения](#переменные-окружения)
- [Основные команды](#основные-команды)
- [Документация API](#документация-api)
- [Лицензия](#лицензия)

## Описание
Foodgram позволяет пользователям:
- Публиковать рецепты
- Искать и фильтровать рецепты
- Добавлять рецепты в избранное
- Формировать список покупок
- Подписываться на других пользователей

## Структура проекта
- `backend/` — серверная часть на Django/Django REST Framework
- `frontend/` — клиентская часть на React
- `infra/` — инфраструктурные файлы и конфигурации Docker Compose
- `data/` — статические данные для импорта (ингредиенты, теги)

## Требования
- Docker
- Docker Compose

## Установка и запуск
1. Клонируйте репозиторий:
   ```bash
   git clone <адрес репозитория>
   cd foodgram
   ```
2. Перейдите в папку `infra` и запустите проект:
   ```bash
   docker-compose up --build
   ```
   После запуска сервисы будут доступны по адресам:
   - Фронтенд: http://localhost/
   - API и документация: http://localhost/api/docs/

## Переменные окружения
Файл `.env` должен быть размещён в директории `backend/`. Пример содержимого:
```
DB_ENGINE=django.db.backends.postgresql
DB_NAME=foodgram
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=foodgram_password
DB_HOST=db
DB_PORT=5432
SECRET_KEY=<секретный_ключ>
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Основные команды
- Миграции базы данных:
  ```bash
  python manage.py migrate
  ```
- Сбор статики:
  ```bash
  python manage.py collectstatic --noinput
  ```
- Импорт ингредиентов и тегов:
  ```bash
  python manage.py import_ingredients
  python manage.py import_tags
  ```

## Документация API
- Swagger/OpenAPI: http://localhost/api/docs/
- Примеры запросов см. в коллекции Postman (`postman_collection/`)

## Зависимости
- Backend: Django, Django REST Framework, djoser, gunicorn, psycopg2-binary и др. (см. `backend/requirements.txt`)
- Frontend: React, react-router-dom и др. (см. `frontend/package.json`)

## Лицензия
Проект распространяется под лицензией MIT.

---

