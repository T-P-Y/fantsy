import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from app.config import BOT_TOKEN, PROXY_URL
from app.database.models import engine, Base
from app.database.requests import seed_items
from app.handlers import start, tavern, dungeon, shop, quests, forge, lore, gathering, hall_of_fame


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s"
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_items()
    logging.info("Database tables created and seeded.")

    session = AiohttpSession(proxy=PROXY_URL) if PROXY_URL else None
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(tavern.router)
    dp.include_router(dungeon.router)
    dp.include_router(shop.router)
    dp.include_router(quests.router)
    dp.include_router(forge.router)
    dp.include_router(lore.router)
    dp.include_router(gathering.router)
    dp.include_router(hall_of_fame.router)

    logging.info("Starting Dark Fantasy RPG bot...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
