"""
Обработчики команд и callback-запросов Telegram бота.
"""

import logging
from datetime import datetime

from aiogram import Router, F
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import Message, CallbackQuery, BufferedInputFile

from bot.keyboards import (
    main_menu_keyboard,
    stocks_keyboard,
    stock_detail_keyboard,
    currencies_keyboard,
    currency_detail_keyboard,
    chart_period_keyboard,
    news_keyboard,
    ai_menu_keyboard,
    ai_stocks_keyboard,
    ai_currencies_keyboard,
)
from parser.news_parser import get_latest_news
from market.stocks_api import get_stock_price, get_all_stocks_prices, get_stock_history
from market.currency_api import get_all_currency_rates, get_currency_history
from market.charts import create_stock_chart, create_currency_chart
from services.ai_service import ai_service
from config import TRACKED_STOCKS, TRACKED_CURRENCIES

logger = logging.getLogger(__name__)
router = Router()

# ─────────────────────────────────────────────
# Вспомогательные функции форматирования
# ─────────────────────────────────────────────

def fmt_change(change, change_percent) -> str:
    """Форматирует изменение цены с эмодзи."""
    if change is None or change_percent is None:
        return "н/д"
    arrow = "📈" if change >= 0 else "📉"
    sign = "+" if change >= 0 else ""
    return f"{arrow} {sign}{change:.2f} ({sign}{change_percent:.2f}%)"


def sentiment_emoji(sentiment: str) -> str:
    return {"positive": "✅", "negative": "❌", "neutral": "⚪️"}.get(sentiment, "⚪️")


def sentiment_ru(sentiment: str) -> str:
    return {"positive": "позитивный", "negative": "негативный", "neutral": "нейтральный"}.get(sentiment, "нейтральный")


def prediction_emoji(pred: str) -> str:
    return {"growth": "🚀", "fall": "💥", "neutral": "➡️", "sideways": "↔️"}.get(pred, "➡️")


def prediction_ru(pred: str) -> str:
    return {
        "growth": "рост", "fall": "падение",
        "neutral": "без изменений", "sideways": "боковое движение",
    }.get(pred, "неопределённо")


def confidence_bar(pct: int) -> str:
    """Визуальная шкала уверенности."""
    filled = round(pct / 10)
    return "█" * filled + "░" * (10 - filled) + f" {pct}%"


# ─────────────────────────────────────────────
# /start
# ─────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        "👋 <b>Добро пожаловать в InvestBot!</b>\n\n"
        "Я помогаю следить за российским фондовым рынком:\n\n"
        "📰 <b>Новости</b> — последние инвестиционные события\n"
        "📈 <b>Акции</b> — котировки и графики MOEX\n"
        "💱 <b>Валюты</b> — курсы USD, EUR, CNY к рублю\n"
        "🤖 <b>AI Анализ</b> — прогнозы на основе новостей\n\n"
        "Выберите раздел в меню ниже 👇"
    )
    await message.answer(text, reply_markup=main_menu_keyboard(), parse_mode="HTML")


# ─────────────────────────────────────────────
# /news + кнопка
# ─────────────────────────────────────────────

@router.message(Command("news"))
@router.message(F.text == "📰 Новости")
async def cmd_news(message: Message):
    await message.answer("⏳ Загружаю последние новости...")

    articles = await get_latest_news(limit=8)
    if not articles:
        await message.answer("😔 Новостей пока нет. Попробуйте позже.")
        return

    for article in articles:
        date_str = ""
        if article.date:
            date_str = article.date.strftime("%d.%m.%Y %H:%M")

        sentiment_line = ""
        if article.ai_sentiment:
            emoji = sentiment_emoji(article.ai_sentiment)
            sentiment_line = f"\n{emoji} Сентимент: <i>{sentiment_ru(article.ai_sentiment)}</i>"

        text = (
            f"📈 <b>Инвестиционные новости</b>\n\n"
            f"<b>{article.title}</b>\n\n"
        )
        if article.description:
            text += f"{article.description[:300]}...\n\n"
        text += (
            f"🗞 Источник: {article.source}"
            f"{(' | ' + date_str) if date_str else ''}"
            f"{sentiment_line}"
        )

        try:
            await message.answer(
                text,
                reply_markup=news_keyboard(article.link),
                parse_mode="HTML",
                disable_web_page_preview=True,
            )
        except Exception as e:
            logger.warning(f"Ошибка отправки новости: {e}")


# ─────────────────────────────────────────────
# /stocks + кнопка
# ─────────────────────────────────────────────

@router.message(Command("stocks"))
@router.message(F.text == "📈 Акции")
async def cmd_stocks(message: Message):
    await message.answer(
        "📊 <b>Отслеживаемые акции</b>\n\nВыберите акцию для просмотра:",
        reply_markup=stocks_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("stock:"))
async def cb_stock_detail(callback: CallbackQuery):
    ticker = callback.data.split(":")[1]
    await callback.answer("⏳ Загружаю данные...")

    data = get_stock_price(ticker)
    if not data:
        await callback.message.edit_text(
            f"❌ Не удалось получить данные для <b>{ticker}</b>. Попробуйте позже.",
            parse_mode="HTML",
        )
        return

    company_name = data.get("name", ticker)
    price = data["price"]

    text = (
        f"📊 <b>{company_name} ({ticker})</b>\n\n"
        f"💰 Цена: <b>{price:.2f} ₽</b>\n"
        f"📉 Изменение: {fmt_change(data.get('change'), data.get('change_percent'))}\n"
    )
    if data.get("volume"):
        text += f"📦 Объём: {int(data['volume']):,}\n"
    text += f"\n🕐 Обновлено: {datetime.now().strftime('%H:%M %d.%m.%Y')}"

    await callback.message.edit_text(
        text,
        reply_markup=stock_detail_keyboard(ticker),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "stocks:all")
async def cb_stocks_all(callback: CallbackQuery):
    await callback.answer("⏳ Загружаю котировки...")

    stocks_data = get_all_stocks_prices()
    if not stocks_data:
        await callback.message.edit_text("❌ Не удалось получить котировки. Попробуйте позже.")
        return

    lines = ["📈 <b>Котировки акций MOEX</b>\n"]
    for s in stocks_data:
        change_icon = "🟢" if (s.get("change") or 0) >= 0 else "🔴"
        sign = "+" if (s.get("change") or 0) >= 0 else ""
        cp = s.get("change_percent")
        cp_str = f" ({sign}{cp:.2f}%)" if cp is not None else ""
        lines.append(
            f"{change_icon} <b>{s['ticker']}</b>: {s['price']:.2f} ₽{cp_str}"
        )

    lines.append(f"\n🕐 {datetime.now().strftime('%H:%M %d.%m.%Y')}")

    await callback.message.edit_text(
        "\n".join(lines),
        reply_markup=stocks_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "back:stocks")
async def cb_back_stocks(callback: CallbackQuery):
    await callback.message.edit_text(
        "📊 <b>Отслеживаемые акции</b>\n\nВыберите акцию для просмотра:",
        reply_markup=stocks_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


# ─────────────────────────────────────────────
# /currency + кнопка
# ─────────────────────────────────────────────

@router.message(Command("currency"))
@router.message(F.text == "💱 Валюты")
async def cmd_currency(message: Message):
    await message.answer(
        "💱 <b>Курсы валют</b>\n\nВыберите валюту для просмотра:",
        reply_markup=currencies_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("currency:") & ~F.data.startswith("currency:all"))
async def cb_currency_detail(callback: CallbackQuery):
    code = callback.data.split(":")[1]
    if code == "all":
        await cb_currencies_all(callback)
        return

    await callback.answer("⏳ Загружаю курс...")

    rates = get_all_currency_rates()
    data = next((r for r in rates if r["code"] == code), None)

    if not data:
        await callback.message.edit_text(
            f"❌ Не удалось получить курс {code}/RUB.",
            parse_mode="HTML",
        )
        return

    currency_flags = {"USD": "🇺🇸", "EUR": "🇪🇺", "CNY": "🇨🇳"}
    flag = currency_flags.get(code, "💱")

    text = (
        f"{flag} <b>{data['name']} ({code}/RUB)</b>\n\n"
        f"💰 Курс: <b>{data['rate']:.4f} ₽</b>\n"
        f"📉 Изменение: {fmt_change(data.get('change'), data.get('change_percent'))}\n"
        f"\n🕐 Данные ЦБ РФ: {datetime.now().strftime('%H:%M %d.%m.%Y')}"
    )

    await callback.message.edit_text(
        text,
        reply_markup=currency_detail_keyboard(code),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "currency:all")
async def cb_currencies_all(callback: CallbackQuery):
    await callback.answer("⏳ Загружаю курсы...")

    rates = get_all_currency_rates()
    if not rates:
        await callback.message.edit_text("❌ Не удалось получить курсы валют.")
        return

    flags = {"USD": "🇺🇸", "EUR": "🇪🇺", "CNY": "🇨🇳"}
    lines = ["💱 <b>Курсы валют (ЦБ РФ)</b>\n"]
    for r in rates:
        flag = flags.get(r["code"], "💱")
        change_icon = "🟢" if (r.get("change") or 0) >= 0 else "🔴"
        sign = "+" if (r.get("change") or 0) >= 0 else ""
        cp = r.get("change_percent")
        cp_str = f" ({sign}{cp:.2f}%)" if cp is not None else ""
        lines.append(f"{flag} {change_icon} <b>{r['code']}/RUB</b>: {r['rate']:.4f} ₽{cp_str}")

    lines.append(f"\n🕐 {datetime.now().strftime('%H:%M %d.%m.%Y')}")

    await callback.message.edit_text(
        "\n".join(lines),
        reply_markup=currencies_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "back:currencies")
async def cb_back_currencies(callback: CallbackQuery):
    await callback.message.edit_text(
        "💱 <b>Курсы валют</b>\n\nВыберите валюту для просмотра:",
        reply_markup=currencies_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


# ─────────────────────────────────────────────
# Графики
# ─────────────────────────────────────────────

@router.callback_query(F.data.startswith("chart:"))
async def cb_chart_choose_period(callback: CallbackQuery):
    parts = callback.data.split(":")
    asset_type = parts[1]   # stock / currency
    symbol = parts[2]

    await callback.message.edit_text(
        f"📊 Выберите период графика для <b>{symbol}</b>:",
        reply_markup=chart_period_keyboard(asset_type, symbol),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data.startswith("chart_period:"))
async def cb_chart_render(callback: CallbackQuery):
    parts = callback.data.split(":")
    asset_type = parts[1]
    symbol = parts[2]
    period = parts[3]

    period_labels = {"1day": "1 день", "1week": "1 неделя", "1month": "1 месяц"}
    await callback.answer(f"⏳ Строю график за {period_labels.get(period, period)}...")

    if asset_type == "stock":
        df = get_stock_history(symbol, period)
        company_name = ""
        for s in TRACKED_STOCKS:
            if s["ticker"] == symbol:
                company_name = s["name"]
                break

        chart_buf = create_stock_chart(symbol, df, period, company_name)
        caption = f"📊 <b>{company_name} ({symbol})</b> — {period_labels.get(period, period)}"

    else:  # currency
        df = get_currency_history(symbol, period)
        currency_names = {"USD": "Доллар США", "EUR": "Евро", "CNY": "Китайский юань"}
        chart_buf = create_currency_chart(symbol, df, period)
        caption = f"💱 <b>{currency_names.get(symbol, symbol)}/RUB</b> — {period_labels.get(period, period)}"

    if not chart_buf:
        await callback.message.answer("❌ Не удалось построить график. Данные недоступны.")
        return

    photo = BufferedInputFile(chart_buf.read(), filename=f"{symbol}_{period}.png")
    await callback.message.answer_photo(
        photo=photo,
        caption=caption,
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("back:stock:"))
async def cb_back_stock_detail(callback: CallbackQuery):
    ticker = callback.data.split(":")[-1]
    await callback.answer()
    # Перенаправляем к деталям акции
    callback.data = f"stock:{ticker}"
    await cb_stock_detail(callback)


@router.callback_query(F.data.startswith("back:currency:"))
async def cb_back_currency_detail(callback: CallbackQuery):
    code = callback.data.split(":")[-1]
    await callback.answer()
    callback.data = f"currency:{code}"
    await cb_currency_detail(callback)


# ─────────────────────────────────────────────
# AI Анализ
# ─────────────────────────────────────────────

@router.message(Command("analyze"))
async def cmd_analyze(message: Message, command: CommandObject):
    if not command.args:
        await message.answer(
            "ℹ️ Укажите тикер акции:\n"
            "<code>/analyze SBER</code>\n\n"
            "Или используйте кнопку 🤖 AI Анализ",
            parse_mode="HTML",
        )
        return

    ticker = command.args.strip().upper()
    valid_tickers = {s["ticker"] for s in TRACKED_STOCKS}
    if ticker not in valid_tickers:
        await message.answer(
            f"❌ Тикер <b>{ticker}</b> не найден в списке отслеживаемых акций.\n\n"
            f"Доступные: {', '.join(valid_tickers)}",
            parse_mode="HTML",
        )
        return

    await _send_stock_analysis(message, ticker)


@router.message(F.text == "🤖 AI Анализ")
async def cmd_ai_menu(message: Message):
    await message.answer(
        "🤖 <b>AI Анализ рынка</b>\n\n"
        "Выберите тип анализа:",
        reply_markup=ai_menu_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "ai:choose_stock")
async def cb_ai_choose_stock(callback: CallbackQuery):
    await callback.message.edit_text(
        "📈 Выберите акцию для AI анализа:",
        reply_markup=ai_stocks_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "ai:choose_currency")
async def cb_ai_choose_currency(callback: CallbackQuery):
    await callback.message.edit_text(
        "💱 Выберите валюту для AI анализа:",
        reply_markup=ai_currencies_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "back:ai_menu")
async def cb_back_ai_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🤖 <b>AI Анализ рынка</b>\n\nВыберите тип анализа:",
        reply_markup=ai_menu_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data.startswith("analyze:stock:"))
async def cb_analyze_stock(callback: CallbackQuery):
    ticker = callback.data.split(":")[2]
    await callback.answer("🤖 Анализирую...")
    await _send_stock_analysis(callback.message, ticker)


@router.callback_query(F.data.startswith("analyze:currency:"))
async def cb_analyze_currency(callback: CallbackQuery):
    code = callback.data.split(":")[2]
    await callback.answer("🤖 Анализирую...")
    await _send_currency_analysis(callback.message, code)


@router.message(Command("analyze_currency"))
async def cmd_analyze_currency(message: Message, command: CommandObject):
    if not command.args:
        await message.answer(
            "ℹ️ Укажите код валюты:\n<code>/analyze_currency USD</code>",
            parse_mode="HTML",
        )
        return

    code = command.args.strip().upper()
    valid_codes = {c["code"] for c in TRACKED_CURRENCIES}
    if code not in valid_codes:
        await message.answer(
            f"❌ Валюта <b>{code}</b> не поддерживается.\n"
            f"Доступные: {', '.join(valid_codes)}",
            parse_mode="HTML",
        )
        return

    await _send_currency_analysis(message, code)


async def _send_stock_analysis(message: Message, ticker: str):
    """Формирует и отправляет AI анализ акции."""
    status_msg = await message.answer(f"🤖 Анализирую <b>{ticker}</b>...", parse_mode="HTML")

    # Получаем цену
    stock_data = get_stock_price(ticker)
    if not stock_data:
        await status_msg.edit_text(f"❌ Не удалось получить данные для <b>{ticker}</b>.", parse_mode="HTML")
        return

    # Запрашиваем AI анализ
    analysis = await ai_service.get_stock_analysis(ticker)
    if not analysis:
        await status_msg.edit_text("❌ AI анализ недоступен. Попробуйте позже.")
        return

    company_name = stock_data.get("name", ticker)
    price = stock_data["price"]

    # Ключевые факторы
    factors_text = ""
    if analysis.get("key_factors"):
        factors = "\n".join(f"  • {f}" for f in analysis["key_factors"])
        factors_text = f"\n\n🔑 <b>Ключевые факторы:</b>\n{factors}"

    cached_note = ""
    if analysis.get("_cached"):
        cached_note = f"\n\n<i>💾 Из кэша: {analysis['_cached_at']}</i>"

    text = (
        f"📊 <b>AI Анализ акции {ticker}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏢 Компания: <b>{company_name}</b>\n"
        f"💰 Цена: <b>{price:.2f} ₽</b>\n"
        f"📉 Изменение: {fmt_change(stock_data.get('change'), stock_data.get('change_percent'))}\n\n"
        f"🎭 Сентимент: {sentiment_emoji(analysis['sentiment'])} <b>{sentiment_ru(analysis['sentiment'])}</b>\n\n"
        f"🚀 Вероятность роста:\n"
        f"<code>{confidence_bar(analysis['growth_probability'])}</code>\n\n"
        f"💥 Вероятность падения:\n"
        f"<code>{confidence_bar(analysis['fall_probability'])}</code>\n\n"
        f"🔮 Прогноз: {prediction_emoji(analysis['prediction'])} <b>{prediction_ru(analysis['prediction'])}</b>\n"
        f"📐 Уверенность: {analysis['confidence']}%\n\n"
        f"💬 <b>Вывод:</b>\n{analysis['summary']}"
        f"{factors_text}"
        f"{cached_note}"
    )

    await status_msg.edit_text(text, parse_mode="HTML")


async def _send_currency_analysis(message: Message, code: str):
    """Формирует и отправляет AI анализ валюты."""
    currency_names = {"USD": "Доллар США", "EUR": "Евро", "CNY": "Китайский юань"}
    currency_flags = {"USD": "🇺🇸", "EUR": "🇪🇺", "CNY": "🇨🇳"}

    name = currency_names.get(code, code)
    flag = currency_flags.get(code, "💱")

    status_msg = await message.answer(
        f"🤖 Анализирую {flag} <b>{code}/RUB</b>...", parse_mode="HTML"
    )

    # Получаем курс
    rates = get_all_currency_rates()
    rate_data = next((r for r in rates if r["code"] == code), None)
    if not rate_data:
        await status_msg.edit_text(f"❌ Не удалось получить курс {code}/RUB.")
        return

    # AI анализ
    analysis = await ai_service.get_currency_analysis(code)
    if not analysis:
        await status_msg.edit_text("❌ AI анализ недоступен. Попробуйте позже.")
        return

    trend_map = {
        "strengthening": ("📈 укрепление рубля", "🟢"),
        "weakening": ("📉 ослабление рубля", "🔴"),
        "stable": ("➡️ стабильность", "🟡"),
    }
    trend_text, trend_icon = trend_map.get(analysis.get("ruble_trend", "stable"), ("➡️ стабильность", "🟡"))

    factors_text = ""
    if analysis.get("key_factors"):
        factors = "\n".join(f"  • {f}" for f in analysis["key_factors"])
        factors_text = f"\n\n🔑 <b>Ключевые факторы:</b>\n{factors}"

    cached_note = ""
    if analysis.get("_cached"):
        cached_note = f"\n\n<i>💾 Из кэша: {analysis['_cached_at']}</i>"

    text = (
        f"{flag} <b>AI Анализ {code}/RUB</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Курс: <b>{rate_data['rate']:.4f} ₽</b>\n"
        f"📉 Изменение: {fmt_change(rate_data.get('change'), rate_data.get('change_percent'))}\n\n"
        f"📊 Тренд рубля: {trend_icon} <b>{trend_text}</b>\n\n"
        f"📈 Вероятность роста {code}/RUB:\n"
        f"<code>{confidence_bar(analysis['growth_probability'])}</code>\n\n"
        f"📉 Вероятность падения {code}/RUB:\n"
        f"<code>{confidence_bar(analysis['fall_probability'])}</code>\n\n"
        f"📐 Уверенность: {analysis['confidence']}%\n\n"
        f"💬 <b>Вывод:</b>\n{analysis['summary']}"
        f"{factors_text}"
        f"{cached_note}"
    )

    await status_msg.edit_text(text, parse_mode="HTML")
