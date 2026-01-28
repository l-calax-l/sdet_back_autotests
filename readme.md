# 🧪 SDET Back Autotests - WordPress API Testing

> Автоматизированное тестирование WordPress REST API с валидацией данных в MySQL базе данных

**Проект:** Задание D1 - Тестирование API с проверкой БД  
**Автор:** Салихов Ильяс  
**Стек:** Python 3.10, Pytest, Allure, MySQL, Docker  
**Дата:** Январь 2026

---

## 📋 Описание проекта

Проект содержит автоматизированные тесты для WordPress REST API с интеграционными проверками базы данных MySQL.

**Основная цель:** Проверить, что операции через API (создание, редактирование, удаление) корректно отражаются в базе данных.

### Покрытие тест-кейсами:
#### D1
- ✅ **TC-01-03:** Позитивные тесты для постов (CRUD)
- ✅ **TC-04-06:** Негативные тесты для постов (Security, Validation)
- ✅ **TC-07-09:** Позитивные тесты для пользователей (CRUD)
- ✅ **TC-10-11:** Негативные тесты для пользователей (Authorization, Constraints)

#### D2
- ✅ **TC-01-05:** Позитивные тесты для проверки GET-запросов с подготовкой тестовых данных в БД
- ✅ **TC-06-09:** Негативные тесты для проверки GET-запросов с подготовкой тестовых данных в БД

**Всего:** 20 автоматизированных тест-кейсов. 📝 Подробные тест-кейсы доступны в Google таблицах:  
👉 [Ссылка на тест-кейсы D1 и D2](https://docs.google.com/spreadsheets/d/1OHNhPGOI5iY4LxLFXtk7ql4_VPQhqMu6IUWxrzWgLrk/edit?gid=0#gid=0)

---


## 🛠️ Технологии

| Технология           | Назначение |
|----------------------|------------|
| **Python 3.10**      | Язык программирования |
| **Pytest**           | Фреймворк для тестирования |
| **Requests**         | HTTP клиент для API запросов |
| **PyMySQL**          | Работа с MySQL базой данных |
| **Pydantic Settings** | Управление конфигурацией с валидацией |
| **Allure**           | Генерация красивых HTML отчётов |
| **Docker Compose**   | Развёртывание WordPress + MySQL |

---


## ⚙️ Установка и настройка

### 1️⃣ Клонировать репозиторий

```bash
git clone https://github.com/l-calax-l/sdet_back_autotests.git
cd sdet_back_autotests
```

### 2️⃣ Создать виртуальное окружение

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3️⃣ Установить зависимости

```bash
pip install -r requirements.txt
```

### 4️⃣ Запустить WordPress + MySQL в Docker

```bash
docker-compose up -d
```

### 5️⃣ Настроить WordPress

1. Открыть в браузере: http://localhost:8000
2. Выбрать язык: **Русский**
3. Заполнить форму установки:
	+ Название сайта – lastname-site-probation
	+ Имя пользователя – Firstname.LastName 
	+ Пароль - 123-Test 
	+ e-mail – firstname.lastname@simbirsoft.com

### 6️⃣ Установить плагин Basic Authentication

```bash
# Найти ID контейнера WordPress
docker ps

# Войти в контейнер
docker exec -it tainer_id> bash

# Внутри контейнера
apt-get update && apt-get install git -y
cd /var/www/html/wp-content/plugins
git clone https://github.com/WP-API/Basic-Auth.git
exit
```

Активировать плагин в админке: http://localhost:8000/wp-admin/plugins.php

### 7️⃣ Создать файл `.env` (опционально)

```bash
# .env
WP_API_USER=Firstname.LastName
WP_API_PASS=123-Test
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=wordpress
DB_PASS=wordpress
DB_NAME=wordpress
```

---

## 🚀 Запуск тестов


### С Allure отчётом:

```bash
# Запуск тестов с генерацией результатов
pytest tests/ -v --alluredir=allure-results

# Генерация и открытие HTML отчёта
allure serve allure-results
```

### Отдельные наборы тестов:

```bash
# Только позитивные тесты постов
pytest tests/D1/test_posts_positive.py -v

# Только негативные тесты
pytest tests/D1/test_posts_negative.py tests/test_users_negative.py -v

# Конкретный тест
pytest tests/D1/test_posts_positive.py::test_tc001_create_post_and_verify_in_db -v
```

## 📊 Результаты тестов

### Статистика:

* для D1:

| Категория | Кол-во | Статус                 |
|-----------|--------|------------------------|
| **Позитивные тесты <br/>(Posts)** | 3      | ✅ PASSED               |
| **Негативные тесты <br/>(Posts)** | 3      | ✅ PASSED               |
| **Позитивные тесты <br/>(Users)** | 3      | ✅ PASSED               |
| **Негативные тесты <br/>(Users)** | 2      | ⚠️ 1 PASSED<br/>, 1 XFAIL   |
| **Всего** | **11** | **10 PASSED,<br/> 1 XFAIL** |

* для D2:

| Категория                          | Кол-во | Статус       |
|------------------------------------|----------|--------------|
| **Позитивные тесты <br/>(Users/Posts)** | 5        | ✅ PASSED     |
| **Негативные тесты <br/>(Users/Posts)** | 4        | ✅ PASSED     ||
| **Всего**                          | **9**    | **9 PASSED** |

### Известные проблемы:

- **TC-011** (XFAIL): WordPress возвращает 500 вместо 4xx при попытке создать пользователя с существующим email. Это баг WordPress API, функционально constraint работает корректно.
**Файл теста:**`tests/test_users_negative.py:71`
---


## 🔧 Конфигурация

Настройки хранятся в `config.py` с использованием **Pydantic Settings**:

- Поддержка `.env` файлов
- Валидация типов данных
- Автодополнение в IDE
- Переопределение через переменные окружения

**Основные параметры:**

```python
# WordPress API credentials
WP_BASE_URL=http://localhost:8000
WP_API_USER=firstname.lastname
WP_API_PASS=password

# Database credentials
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=wordpress
DB_PASS=wordpress
DB_NAME=wordpress
```

---

## 📸 Allure отчёты

После запуска с `--alluredir=allure-results` и команды `allure serve`, откроется красивый HTML отчёт с:

- ✅ Статистикой прохождения тестов
- ✅ Временем выполнения
- ✅ Детализацией шагов
- ✅ Attachments (API responses, DB records)
- ✅ Группировкой по Features и Stories
- ✅ Историей запусков

### Скриншоты

<details>
  <summary><strong>📈 Обзор выполнения тестов (кликни, чтобы развернуть)</strong></summary>
  
  ![Обзор отчета Allure](image\overview.png)
</details>

<details>
  <summary><strong>📄 Детализация PASSED тест-кейса (кликни, чтобы развернуть)</strong></summary>
  
  ![Детализация шагов теста](image\passed.png)
</details>

<details>
  <summary><strong>📄 Детализация XFAIL тест-кейса (кликни, чтобы развернуть)</strong></summary>
  
  ![Детализация шагов теста](image\xfail.png)
</details>


---

## 📚 Документация

- [WordPress REST API](https://developer.wordpress.org/rest-api/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Allure Framework](https://docs.qameta.io/allure/)
- [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)

---

## 🤝 Contributing

Проект создан в рамках стажировки SDET в SimbirSoft.

## ✨ Автор

**Салихов Ильяс Ильдарович**  
SDET | UlGU Applied Mathematics and IT  
Ulyanovsk, 2026
---

