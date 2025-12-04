# Архитектура веб-приложения Music Studio

## 1. Общая архитектура приложения

```mermaid
flowchart TD
    A[Пользователь] -->|HTTP запрос| B[FastAPI сервер]
    B -->|Проверка авторизации| C{Авторизован?}
    C -->|Нет| D[Страница входа]
    C -->|Да| E[Получение текущего пользователя]
    E -->|SQL запрос| F[(PostgreSQL БД)]
    F -->|Результат| E
    E -->|Роль пользователя| G{Роль?}
    G -->|Admin| H[Админ панель]
    G -->|Employee| I[Панель сотрудника]
    G -->|Client| J[Панель клиента]
    H -->|SQL запросы| F
    I -->|SQL запросы| F
    J -->|SQL запросы| F
    F -->|Данные| K[Jinja2 шаблоны]
    K -->|HTML| A
```

## 2. Процесс обработки запроса на создание бронирования

```mermaid
flowchart TD
    A[Клиент: Создать бронирование] -->|POST /bookings/create| B[FastAPI обработчик]
    B -->|Проверка роли| C{Роль = Client?}
    C -->|Нет| D[Ошибка 403]
    C -->|Да| E[Получение данных формы]
    E -->|studio_id, start_time, end_time, equipment_ids| F[Подключение к БД]
    F -->|get_db| G[(PostgreSQL)]
    G -->|Создание курсора| H[cur = get_cursor]
    H -->|Вызов процедуры| I[procedures.sql: create_booking]
    I -->|Проверка доступности студии| J{Студия свободна?}
    J -->|Нет| K[Ошибка: студия занята]
    J -->|Да| L[Создание записи в Bookings]
    L -->|Добавление оборудования| M[Вставка в Booking_Equipment]
    M -->|Логирование| N[INSERT INTO Logs]
    N -->|COMMIT| O[Получение booking_id]
    O -->|SELECT booking_id| P[Получение total_cost]
    P -->|Вызов процедуры| Q[procedures.sql: generate_invoice]
    Q -->|Создание платежа| R[INSERT INTO Payments]
    R -->|COMMIT| S[Закрытие соединения]
    S -->|Redirect| T[/bookings - список бронирований]
    T -->|SQL запрос| U[views.sql: v_bookings_users_studios]
    U -->|Результат| V[HTML шаблон bookings.html]
    V -->|Отображение| A
```

## 3. Типы SQL-запросов и их источники

```mermaid
flowchart LR
    A[FastAPI обработчик] -->|Выполняет| B{Тип запроса}
    B -->|Простые CRUD| C[simple_queries.sql]
    B -->|Сложная логика| D[complex_queries.sql]
    B -->|Агрегация| E[grouped_queries.sql]
    B -->|Хранимые процедуры| F[procedures.sql]
    B -->|Представления| G[views.sql]
    
    C -->|SELECT, INSERT, UPDATE, DELETE, JOIN| H[(PostgreSQL)]
    D -->|Подзапросы, EXISTS, оконные функции| H
    E -->|GROUP BY, HAVING, UNION, агрегаты| H
    F -->|create_booking, cancel_booking, generate_invoice| H
    G -->|v_bookings_users_studios, v_same_day_studio_bookings| H
    
    H -->|Результат| I[Python dict/list]
    I -->|Передача| J[Jinja2 шаблон]
    J -->|HTML| K[Пользователь]
```

## 4. Процесс аутентификации

```mermaid
flowchart TD
    A[Пользователь вводит email/password] -->|POST /login| B[FastAPI: login]
    B -->|SQL запрос| C[simple_queries.sql: SELECT * FROM Users WHERE email = %s]
    C -->|Результат| D{Пользователь найден?}
    D -->|Нет| E[Ошибка: Неверные credentials]
    D -->|Да| F[Проверка пароля bcrypt]
    F -->|Неверный| E
    F -->|Верный| G[Установка cookie user_id]
    G -->|SQL запрос| H[simple_queries.sql: INSERT INTO Logs]
    H -->|COMMIT| I[Redirect /dashboard]
    I -->|GET /dashboard| J[get_current_user]
    J -->|SQL запрос| K[simple_queries.sql: SELECT u.*, r.role_name FROM Users u JOIN Roles r]
    K -->|Результат| L{Роль?}
    L -->|Admin| M[admin_dashboard.html]
    L -->|Employee| N[employee_dashboard.html]
    L -->|Client| O[client_dashboard.html]
    M -->|Отображение| P[Пользователь]
    N -->|Отображение| P
    O -->|Отображение| P
```

## 5. Процесс получения отчета (Admin)

```mermaid
flowchart TD
    A[Admin: Просмотр отчетов] -->|GET /reports| B[FastAPI: reports]
    B -->|Проверка роли| C{Роль = Admin?}
    C -->|Нет| D[Ошибка 403]
    C -->|Да| E[Подключение к БД]
    E -->|SQL запрос 1| F[grouped_queries.sql: Доход по месяцам<br/>GROUP BY DATE_TRUNC, SUM]
    E -->|SQL запрос 2| G[grouped_queries.sql: Загрузка студий<br/>GROUP BY, HAVING, COUNT]
    E -->|SQL запрос 3| H[grouped_queries.sql: Средняя стоимость<br/>GROUP BY, AVG]
    E -->|SQL запрос 4| I[grouped_queries.sql: Статистика по жанрам<br/>GROUP BY, COUNT]
    E -->|SQL запрос 5| J[complex_queries.sql: Накопительный итог<br/>Оконные функции OVER]
    
    F -->|Результат| K[income_by_month]
    G -->|Результат| L[studio_load]
    H -->|Результат| M[avg_costs]
    I -->|Результат| N[genre_stats]
    J -->|Результат| O[payment_totals]
    
    K -->|Передача| P[reports.html шаблон]
    L -->|Передача| P
    M -->|Передача| P
    N -->|Передача| P
    O -->|Передача| P
    P -->|Отображение| A
```

## 6. Схема работы с хранимыми процедурами

```mermaid
flowchart TD
    A[Запрос на создание бронирования] -->|POST /bookings/create| B[FastAPI обработчик]
    B -->|Подготовка данных| C[user_id, studio_id, start_time, end_time, equipment_ids]
    C -->|Вызов| D[procedures.sql: create_booking]
    D -->|Внутри процедуры| E{Проверка доступности студии}
    E -->|Студия занята| F[RAISE EXCEPTION]
    E -->|Студия свободна| G[INSERT INTO Bookings]
    G -->|Расчет стоимости| H[total_cost = ...]
    H -->|Добавление оборудования| I[INSERT INTO Booking_Equipment]
    I -->|Логирование| J[INSERT INTO Logs]
    J -->|COMMIT| K[Возврат из процедуры]
    K -->|Получение booking_id| L[SELECT booking_id FROM Bookings]
    L -->|Получение стоимости| M[SELECT total_cost FROM Bookings]
    M -->|Вызов процедуры| N[procedures.sql: generate_invoice]
    N -->|Проверка| O{Платеж уже существует?}
    O -->|Да| P[Ничего не делать]
    O -->|Нет| Q[INSERT INTO Payments]
    Q -->|COMMIT| R[Готово]
    P -->|COMMIT| R
    R -->|Redirect| S[/bookings]
```

## 7. Схема использования представлений (Views)

```mermaid
flowchart LR
    A[FastAPI обработчик] -->|Использует| B[views.sql]
    B -->|v_bookings_users_studios| C[INNER JOIN<br/>Bookings + Users + Studios]
    B -->|v_studios_with_optional_bookings| D[LEFT OUTER JOIN<br/>Studios + Bookings]
    B -->|v_same_day_studio_bookings| E[SELF JOIN<br/>Bookings = Bookings]
    B -->|v_booking_equipment_full| F[FULL OUTER JOIN<br/>Bookings + Equipment]
    
    C -->|Результат| G[Список бронирований<br/>с данными пользователей и студий]
    D -->|Результат| H[Студии с опциональными<br/>бронированиями]
    E -->|Результат| I[Бронирования одной студии<br/>в один день]
    F -->|Результат| J[Все бронирования<br/>и все оборудование]
    
    G -->|Передача| K[Jinja2 шаблон]
    H -->|Передача| K
    I -->|Передача| K
    J -->|Передача| K
    K -->|HTML| L[Пользователь]
```

## 8. Общая схема работы без ORM

```mermaid
flowchart TD
    A[Пользователь] -->|HTTP запрос| B[FastAPI]
    B -->|Прямой SQL| C[psycopg/psycopg2]
    C -->|cur.execute| D[(PostgreSQL)]
    D -->|Результат| E[Python dict/list]
    E -->|Обработка| F[FastAPI]
    F -->|Данные| G[Jinja2 шаблон]
    G -->|HTML| A
    
    style B fill:#e1f5ff
    style C fill:#fff4e1
    style D fill:#e8f5e9
    style E fill:#f3e5f5
    style G fill:#fce4ec
```

## 9. Пример: Получение списка пользователей

```mermaid
flowchart TD
    A[Admin: GET /users] -->|Проверка роли| B{Роль = Admin?}
    B -->|Нет| C[Ошибка 403]
    B -->|Да| D[get_db - подключение]
    D -->|SQL запрос| E[simple_queries.sql:<br/>SELECT u.*, r.role_name<br/>FROM Users u JOIN Roles r]
    E -->|Результат| F[users = cur.fetchall]
    F -->|SQL запрос| G[complex_queries.sql:<br/>Пользователи без платежей<br/>EXISTS/NOT EXISTS]
    G -->|Результат| H[users_without_payments]
    H -->|Для каждого пользователя| I[grouped_queries.sql:<br/>COUNT бронирований]
    I -->|Результат| J[booking_count для каждого]
    J -->|Объединение данных| K[users.html шаблон]
    K -->|Отображение| A
```

