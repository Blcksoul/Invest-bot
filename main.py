import asyncio
import logging
import os
import sys

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand, BotCommandScopeDefault

from config import config
from database.db import init_db, close_db, check_db_connection
from bot.bot import create_bot, create_dispatcher
from services.scheduler import setup_scheduler, start_scheduler, stop_scheduler
from parser.news_parser import run_parser


def setup_logging():
    log_dir = os.path.dirname(config.log.file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    log_level = getattr(logging, config.log.level.upper(), logging.INFO)
    handlers = [logging.StreamHandler(sys.stdout)]
    try:
        handlers.append(logging.FileHandler(config.log.file, encoding="utf-8"))
    except Exception:
        pass

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
    )
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("apscheduler").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)


async def main():
    setup_logging()
    logger = logging.getLogger(__name__)

    if not config.telegram.token:
        logger.critical("TELEGRAM_BOT_TOKEN не задан!")
        sys.exit(1)

    # Инициализируем БД ДО создания бота
    logger.info("Инициализация базы данных...")
    await init_db()

    if not await check_db_connection():
        logger.critical("Не удалось подключиться к PostgreSQL!")
        sys.exit(1)
    logger.info("✅ PostgreSQL подключён")

    bot = create_bot()
    dp = create_dispatcher()

    # Регистрируем команды
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="news", description="Последние новости"),
        BotCommand(command="stocks", description="Котировки акций"),
        BotCommand(command="currency", description="Курсы валют"),
        BotCommand(command="analyze", description="AI анализ акции (пример: /analyze SBER)"),
        BotCommand(command="analyze_currency", description="AI анализ валюты (пример: /analyze_currency USD)"),
    ]
    await bot.set_my_commands(commands)
    logger.info("✅ Команды зарегистрированы")

    # Первоначальный парсинг
    try:
        count = await run_parser()
        logger.info(f"✅ Парсинг: {count} новых статей")
    except Exception as e:
        logger.error(f"Ошибка парсинга: {e}")

    # Запускаем планировщик
    setup_scheduler()
    start_scheduler()
    logger.info(f"✅ Планировщик запущен")

    bot_info = await bot.get_me()
    logger.info(f"✅ Бот запущен: @{bot_info.username}")

    try:
        await dp.start_polling(bot, drop_pending_updates=True)
    finally:
        stop_scheduler()
        await close_db()
        await bot.session.close()
        logger.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
