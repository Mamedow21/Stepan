# Хранилище и REST API

Python 3.12: `pip install -r requirements.txt`. Создайте пустую БД students и укажите DB_ENGINE=postgresql, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT. Для тестов нужны права CREATEDB. В режиме auto недоступность TCP ведёт к local.sqlite3; неверный пароль не инициирует переключение. Для автономного запуска задайте DB_ENGINE=sqlite.

```sh
python manage.py migrate
python manage.py seed_db
python manage.py runserver 127.0.0.1:8055
```

Учебная демонстрация на localhost. API допускает анонимное редактирование. Перед внешней публикацией нужны авторизация, разграничение прав, DEBUG=0, HTTPS и постоянный DJANGO_SECRET_KEY.

## Модель

Кафедра формирует группы, студент зачислен в одну группу. Дисциплина связана со студентом через экзамен. Настройки принадлежат сессии независимо от личной карточки.

![Схема](er_diagram.png)

1НФ: отдельная строка на результат, без массива оценок. 2НФ: дата и балл характеризуют всю тройку (студент, предмет, семестр), пересдача заменяет результат. 3НФ: курс определяется группой, название кафедры хранится только в Department. Среднее вычисляется без дублирования. Статус стипендиата включает отличников. Удаление студента каскадно удаляет его оценки через ORM, заполненная группа защищена.

PostgreSQL: bigint identity, varchar, smallint, date, timestamptz; уникальные индексы по кодам и зачётке, B-tree на FK. Миграция 0002 добавляет email. sql/schema_and_seed.sql предназначен для отдельной пустой схемы PostgreSQL вместо миграций предметной области; служебные таблицы Django создаёт migrate.

## Контракт

GET/POST для /api/students/, /api/groups/, /api/grades/; GET/PUT/PATCH/DELETE для соответствующих URL с `{id}/`. GET /api/students/?search=25-101&course=1&status=excellent&ordering=-gpa&page=1&page_size=5 возвращает массив и X-Total-Count. group принимает код или id, min_gpa — порог. Статусы excellent, scholar, debtor. POST /api/students/1/promote/ принимает `{"group":2}`. Swagger: /api/docs/, схема: /api/schema/.

POST /api/grades/ (201 при наличии ключей и свободной комбинации):
```json
{"student":1,"subject":1,"semester":3,"grade":5,"exam_date":"2026-12-10"}
```
Пример ответа:
```json
{"id":101,"student":1,"subject":1,"semester":3,"grade":5,"exam_date":"2026-12-10"}
```
Некорректные поля дают 400, отсутствующий объект 404, успешное удаление 204. GET /api/analytics/summary/ выдаёт groups, subjects, samples и risk (ключ — id студента). Без двух классов risk пуст. Выборка демонстрационная, прогноз не валидирован на независимом потоке.
