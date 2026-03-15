"""
Клавиатуры и инлайн-кнопки для Telegram бота.
"""

from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from config import TRACKED_STOCKS, TRACKED_CURRENCIES


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота."""
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📰 Новости"),
        KeyboardButton(text="📈 Акции"),
    )
    builder.row(
        KeyboardButton(text="💱 Валюты"),
        KeyboardButton(text="🤖 AI Анализ"),
    )
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=False)


def stocks_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора акции."""
    builder = InlineKeyboardBuilder()
    for stock in TRACKED_STOCKS:
        builder.button(
            text=f"{stock['ticker']} — {stock['name']}",
            callback_data=f"stock:{stock['ticker']}",
        )
    builder.button(text="🔄 Обновить все", callback_data="stocks:all")
    builder.adjust(1)
    return builder.as_markup()


def stock_detail_keyboard(ticker: str) -> InlineKeyboardMarkup:
    """Клавиатура детального просмотра акции."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 График", callback_data=f"chart:stock:{ticker}"),
        InlineKeyboardButton(text="🤖 AI Анализ", callback_data=f"analyze:stock:{ticker}"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back:stocks"),
    )
    return builder.as_markup()


def chart_period_keyboard(asset_type: str, symbol: str) -> InlineKeyboardMarkup:
    """Клавиатура выбора периода для графика."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="1 день", callback_data=f"chart_period:{asset_type}:{symbol}:1day"),
        InlineKeyboardButton(text="1 неделя", callback_data=f"chart_period:{asset_type}:{symbol}:1week"),
        InlineKeyboardButton(text="1 месяц", callback_data=f"chart_period:{asset_type}:{symbol}:1month"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data=f"back:{asset_type}:{symbol}"),
    )
    return builder.as_markup()


def currencies_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора валюты."""
    builder = InlineKeyboardBuilder()
    currency_emojis = {"USD": "🇺🇸", "EUR": "🇪🇺", "CNY": "🇨🇳"}
    for currency in TRACKED_CURRENCIES:
        emoji = currency_emojis.get(currency["code"], "💱")
        builder.button(
            text=f"{emoji} {currency['code']}/RUB — {currency['name']}",
            callback_data=f"currency:{currency['code']}",
        )
    builder.button(text="🔄 Обновить все", callback_data="currency:all")
    builder.adjust(1)
    return builder.as_markup()


def currency_detail_keyboard(code: str) -> InlineKeyboardMarkup:
    """Клавиатура детального просмотра валюты."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 График", callback_data=f"chart:currency:{code}"),
        InlineKeyboardButton(text="🤖 AI Анализ", callback_data=f"analyze:currency:{code}"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back:currencies"),
    )
    return builder.as_markup()


def news_keyboard(article_link: str) -> InlineKeyboardMarkup:
    """Клавиатура для новости."""
    builder = InlineKeyboardBuilder()
    builder.button(text="📖 Читать полностью", url=article_link)
    return builder.as_markup()


def ai_menu_keyboard() -> InlineKeyboardMarkup:
    """Меню AI анализа."""
    builder = InlineKeyboardBuilder()
    builder.button(text="📈 Анализ акции", callback_data="ai:choose_stock")
    builder.button(text="💱 Анализ валюты", callback_data="ai:choose_currency")
    builder.adjust(1)
    return builder.as_markup()


def ai_stocks_keyboard() -> InlineKeyboardMarkup:
    """Выбор акции для AI анализа."""
    builder = InlineKeyboardBuilder()
    for stock in TRACKED_STOCKS:
        builder.button(
            text=f"{stock['ticker']} — {stock['name']}",
            callback_data=f"analyze:stock:{stock['ticker']}",
        )
    builder.button(text="◀️ Назад", callback_data="back:ai_menu")
    builder.adjust(1)
    return builder.as_markup()


def ai_currencies_keyboard() -> InlineKeyboardMarkup:
    """Выбор валюты для AI анализа."""
    builder = InlineKeyboardBuilder()
    currency_emojis = {"USD": "🇺🇸", "EUR": "🇪🇺", "CNY": "🇨🇳"}
    for currency in TRACKED_CURRENCIES:
        emoji = currency_emojis.get(currency["code"], "💱")
        builder.button(
            text=f"{emoji} {currency['code']}/RUB",
            callback_data=f"analyze:currency:{currency['code']}",
        )
    builder.button(text="◀️ Назад", callback_data="back:ai_menu")
    builder.adjust(1)
    return builder.as_markup()
