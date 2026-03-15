"""
Конфигурация проекта.
Загружает настройки из .env файла.
"""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class DatabaseConfig:
    url: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:password@localhost:5432/invest_bot")
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    name: str = os.getenv("DB_NAME", "invest_bot")
    user: str = os.getenv("DB_USER", "user")
    password: str = os.getenv("DB_PASSWORD", "password")


@dataclass
class TelegramConfig:
    token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")


@dataclass
class OpenAIConfig:
    api_key: str = os.getenv("OPENAI_API_KEY", "")
    model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


@dataclass
class ParserConfig:
    interval_minutes: int = int(os.getenv("NEWS_PARSE_INTERVAL_MINUTES", "15"))
    max_news_per_source: int = int(os.getenv("MAX_NEWS_PER_SOURCE", "10"))


@dataclass
class ChartConfig:
    dpi: int = int(os.getenv("CHART_DPI", "100"))
    figsize_width: int = int(os.getenv("CHART_FIGSIZE_WIDTH", "12"))
    figsize_height: int = int(os.getenv("CHART_FIGSIZE_HEIGHT", "6"))


@dataclass
class LogConfig:
    level: str = os.getenv("LOG_LEVEL", "INFO")
    file: str = os.getenv("LOG_FILE", "logs/bot.log")


@dataclass
class Config:
    db: DatabaseConfig = field(default_factory=DatabaseConfig)
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)
    parser: ParserConfig = field(default_factory=ParserConfig)
    chart: ChartConfig = field(default_factory=ChartConfig)
    log: LogConfig = field(default_factory=LogConfig)


# Список отслеживаемых акций
TRACKED_STOCKS = [
    {"ticker": "GAZP", "name": "Газпром"},
    {"ticker": "SBER", "name": "Сбербанк"},
    {"ticker": "LKOH", "name": "Лукойл"},
    {"ticker": "ROSN", "name": "Роснефть"},
    {"ticker": "GMKN", "name": "ГМК Норникель"},
    {"ticker": "MAGN", "name": "ММК"},
    {"ticker": "NVTK", "name": "Новатэк"},
    {"ticker": "VTBR", "name": "ВТБ"},
    {"ticker": "YNDX", "name": "Яндекс"},
]

# Список отслеживаемых валют
TRACKED_CURRENCIES = [
    {"code": "USD", "name": "Доллар США", "ticker": "USD000UTSTOM"},
    {"code": "EUR", "name": "Евро", "ticker": "EUR_RUB__TOM"},
    {"code": "CNY", "name": "Китайский юань", "ticker": "CNYRUB_TOM"},
]

# MOEX API базовый URL
MOEX_API_BASE = "https://iss.moex.com/iss"

# ЦБ РФ API
CBR_API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"

# Конфигурация по умолчанию
config = Config()
