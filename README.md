# InvestBot — Telegram бот для мониторинга российского фондового рынка

## 📋 Описание

Production-ready Telegram бот для мониторинга российского фондового рынка, курсов валют и инвестиционных новостей с AI анализом.

## 🚀 Возможности

- **📰 Новости** — автоматический парсинг с РБК, Финам, БКС Экспресс, ТАСС, Интерфакс (каждые 15 мин)
- **📈 Акции** — котировки 9 акций MOEX в реальном времени: GAZP, SBER, LKOH, ROSN, GMKN, MAGN, NVTK, VTBR, YNDX
- **💱 Валюты** — курсы USD/EUR/CNY к рублю через ЦБ РФ
- **📊 Графики** — динамические графики цен через matplotlib (1 день / 1 неделя / 1 месяц)
- **🤖 AI Анализ** — прогнозы через OpenAI GPT с кэшированием в PostgreSQL

## 🛠 Технологии

| Компонент | Технология |
|-----------|-----------|
| Telegram Bot | aiogram 3.x |
| База данных | PostgreSQL + SQLAlchemy |
| Парсинг | feedparser + BeautifulSoup |
| Графики | matplotlib |
| AI | OpenAI GPT-4o-mini |
| Планировщик | APScheduler |
| Конфиг | python-dotenv |

## 📁 Структура проекта

```
project/
├── bot/
│   ├── __init__.py
│   ├── bot.py          # Инициализация бота
│   ├── handlers.py     # Обработчики команд
│   └── keyboards.py    # Клавиатуры
├── parser/
│   ├── __init__.py
│   ├── news_parser.py  # Парсер новостей
│   └── sources.py      # Источники новостей
├── market/
│   ├── __init__.py
│   ├── stocks_api.py   # API MOEX акции
│   ├── currency_api.py # API курсов валют
│   └── charts.py       # Построение графиков
├── ai/
│   ├── __init__.py
│   ├── news_analyzer.py    # AI анализ новостей
│   ├── market_predictor.py # AI прогнозы рынка
│   └── prompts.py          # Промпты для AI
├── database/
│   ├── __init__.py
│   ├── db.py           # Подключение к БД
│   └── models.py       # Модели таблиц
├── services/
│   ├── __init__.py
│   ├── scheduler.py    # Планировщик задач
│   └── ai_service.py   # Сервис AI с кэшем
├── config.py           # Конфигурация
├── main.py             # Точка входа
├── requirements.txt
├── .env.example
└── README.md
```

## ⚙️ Установка и запуск

### 1. Клонирование и настройка окружения

```bash
git clone <repo>
cd project
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
TELEGRAM_BOT_TOKEN=your_bot_token      # Получить у @BotFather
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/invest_bot
OPENAI_API_KEY=your_openai_key         # Опционально, для AI анализа
```

### 3. Создание базы данных PostgreSQL

```sql
CREATE DATABASE invest_bot;
CREATE USER invest_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE invest_bot TO invest_user;
```

### 4. Запуск

```bash
python main.py
```

Таблицы создаются автоматически при первом запуске.

## 🤖 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Приветственное сообщение |
| `/news` | Последние инвестиционные новости |
| `/stocks` | Котировки отслеживаемых акций |
| `/currency` | Курсы валют (USD, EUR, CNY) |
| `/analyze SBER` | AI анализ акции |
| `/analyze_currency USD` | AI анализ валюты |

## 🗄️ База данных

### Таблица `articles`
| Поле | Тип | Описание |
|------|-----|----------|
| id | int | PK |
| title | varchar(500) | Заголовок |
| description | text | Описание |
| link | varchar(1000) | Ссылка (уникальная) |
| date | datetime | Дата публикации |
| source | varchar(100) | Источник |
| created_at | datetime | Дата добавления |
| ai_sentiment | varchar(20) | Сентимент AI |
| ai_affected_tickers | varchar(200) | Затронутые тикеры |
| ai_prediction | varchar(20) | Прогноз AI |
| ai_confidence | int | Уверенность AI (0-100) |
| ai_summary | text | Резюме AI |

### Таблица `ai_analysis_cache`
Кэш AI анализа акций и валют (TTL: 2 часа)

## 📊 Источники данных

- **Акции**: [MOEX ISS API](https://iss.moex.com) (бесплатно)
- **Валюты**: [ЦБ РФ JSON API](https://www.cbr-xml-daily.ru)
- **Новости**: RSS-ленты РБК, Финам, БКС Экспресс, ТАСС, Интерфакс
- **AI**: OpenAI GPT-4o-mini

## ⚠️ Примечания

- AI анализ требует ключ OpenAI API (платный сервис)
- При отсутствии OPENAI_API_KEY бот работает без AI функций
- Данные MOEX доступны только в торговые часы (10:00–18:45 МСК)
- RSS ленты некоторых источников могут требовать VPN
