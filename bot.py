"""
Инициализация и запуск Telegram бота.
"""

import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import config
from bot.handlers import router

logger = logging.getLogger(__name__)


def create_bot() -> Bot:
    """Создаёт и возвращает экземпляр бота."""
    if not config.telegram.token:
        raise ValueError("TELEGRAM_BOT_TOKEN не задан в .env файле")

    bot = Bot(
        token=config.telegram.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    return bot


def create_dispatcher() -> Dispatcher:
    """Создаёт и настраивает диспетчер."""
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    return dp
