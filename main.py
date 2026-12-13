import asyncio
import logging
import os
import sys
import subprocess
import aiohttp
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import (
    BotCommand,
    BotCommandScopeDefault,
    MenuButtonWebApp,
    WebAppInfo
)

from config import BOT_TOKEN, AI_ANTIGRAVITY_DIR, AI_ANTIGRAVITY_URL
from handlers import router
from keyboards import DEFAULT_WEBAPP_URL

# Logging sozlamari
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

WEBAPP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "webapp")
_ai_subproc = None


async def ensure_ai_antigravity_running() -> None:
    """Agar AI Antigravity (port 2001) ishlamayotgan bo'lsa, avtomatik fon rejimida ishga tushirish."""
    global _ai_subproc
    if not ("127.0.0.1" in AI_ANTIGRAVITY_URL or "localhost" in AI_ANTIGRAVITY_URL):
        return

    status_url = f"{AI_ANTIGRAVITY_URL}/api/status"
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=1.5)) as session:
            async with session.get(status_url) as resp:
                if resp.status == 200:
                    logger.info(f"AI Antigravity allaqachon ishlab turibdi: {AI_ANTIGRAVITY_URL}")
                    return
    except Exception:
        pass

    app_py = os.path.join(AI_ANTIGRAVITY_DIR, "app.py")
    if not os.path.exists(app_py):
        logger.warning(f"AI Antigravity topilmadi ({app_py}), zaxira AI rejimi ishlaydi.")
        return

    try:
        from urllib.parse import urlparse
        parsed = urlparse(AI_ANTIGRAVITY_URL)
        ai_port = str(parsed.port or 2001)
        env = os.environ.copy()
        env["PORT"] = ai_port
        env["UVICORN_RELOAD"] = "0"
        _ai_subproc = subprocess.Popen(
            [sys.executable, app_py],
            cwd=AI_ANTIGRAVITY_DIR,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
        )
        for _ in range(20):
            await asyncio.sleep(0.5)
            try:
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=1.0)) as session:
                    async with session.get(status_url) as resp:
                        if resp.status == 200:
                            logger.info(f"AI Antigravity avtomatik ishga tushirildi: {AI_ANTIGRAVITY_URL}")
                            return
            except Exception:
                continue
        logger.warning("AI Antigravity ishga tushishi kutilganidan uzoqroq davom etmoqda, fon rejimida davom etadi.")
    except Exception as e:
        logger.warning(f"AI Antigravity ni avtomatik ishga tushirishda xatolik: {e}")


async def health_check(request):
    return web.Response(text="Kichik Alloma AI Bot 24/7 is Running! 🚀")


async def serve_webapp_index(request):
    index_path = os.path.join(WEBAPP_DIR, "index.html")
    if os.path.exists(index_path):
        return web.FileResponse(index_path, headers={"Cache-Control": "no-store"})
    return web.Response(text="Kichik Alloma AI Bot 24/7 is Running! 🚀")


async def proxy_api(request):
    target_url = f"{AI_ANTIGRAVITY_URL}{request.path_qs}"
    body = await request.read()
    headers = {}
    if request.headers.get("Content-Type"):
        headers["Content-Type"] = request.headers["Content-Type"]
    try:
        timeout = aiohttp.ClientTimeout(total=45.0)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.request(request.method, target_url, data=body, headers=headers) as resp:
                resp_bytes = await resp.read()
                return web.Response(
                    body=resp_bytes,
                    status=resp.status,
                    content_type=resp.content_type or "application/json"
                )
    except Exception as e:
        return web.json_response({"status": "error", "detail": str(e)}, status=502)


async def start_web_server(dp: Dispatcher = None, bot: Bot = None, webhook_path: str = None):
    """Mini App statik fayllari, AI Antigravity proxy, Telegram webhook va Render health check serveri"""
    try:
        app = web.Application(client_max_size=25 * 1024 * 1024)
        app.router.add_get("/health", health_check)
        app.router.add_route("*", "/api/{tail:.*}", proxy_api)
        if webhook_path and dp is not None and bot is not None:
            from aiogram.webhook.aiohttp_server import SimpleRequestHandler
            SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=webhook_path)
        app.router.add_get("/", serve_webapp_index)

        @web.middleware
        async def no_cache_webapp_middleware(request, handler):
            try:
                resp = await handler(request)
                if request.path in ("/", "/cosmos.js", "/cosmos.css", "/index.html"):
                    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
                return resp
            except web.HTTPException:
                raise

        app.middlewares.append(no_cache_webapp_middleware)
        if os.path.isdir(WEBAPP_DIR):
            app.router.add_static("/", WEBAPP_DIR, show_index=False)
        runner = web.AppRunner(app)
        await runner.setup()
        port = int(os.environ.get("PORT", 8080))
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()
        logger.info(f"Web server va Mini App {port}-portda ishga tushdi (AI proxy: {AI_ANTIGRAVITY_URL}).")
        return True
    except Exception as e:
        logger.warning(f"Web serverni ishga tushirishda ogohlantirish: {e}")
        return False

async def setup_bot_commands(bot: Bot) -> None:
    """Telegramning pastki chap burchagidagi standart Menu [/] tugmasi va komandalarini o'rnatish"""
    try:
        # 1. Pastdagi asosiy Menu [/] tugmasini standart holatga qaytarish
        from aiogram.types import MenuButtonCommands
        await bot.set_chat_menu_button(menu_button=MenuButtonCommands())
        # 2. Komandalar ro'yxati (/start, /help, /settings)
        commands = [
            BotCommand(command="start", description="🔄 Boshlash / Yangilash"),
            BotCommand(command="help", description="🆘 Yordam va adminga yozish"),
            BotCommand(command="settings", description="⚙️ Sozlamalar va til tanlash"),
        ]
        await bot.set_my_commands(commands=commands, scope=BotCommandScopeDefault())
        logger.info("Bot komandalar menyusi (Menu [/]) muvaffaqiyatli o'rnatildi.")
    except Exception as e:
        logger.warning(f"Buyruqlar menyusini o'rnatishda xatolik: {e}")

async def main() -> None:
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("BOT_TOKEN ko'rsatilmagan! Iltimos, .env faylga token kiriting.")
        sys.exit(1)

    render_url = (os.getenv("RENDER_EXTERNAL_URL", "") or os.getenv("WEBHOOK_BASE_URL", "")).strip().rstrip("/")
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    dp.include_router(router)

    web_started = False
    if render_url.startswith("https://"):
        webhook_path = "/webhook"
        webhook_url = f"{render_url}{webhook_path}"
        # Render cold-start paytida Telegram webhook kutib qolmasligi uchun avval web serverni darhol ochamiz
        web_started = await start_web_server(dp=dp, bot=bot, webhook_path=webhook_path)
        asyncio.create_task(ensure_ai_antigravity_running())
        if web_started:
            try:
                await bot.set_webhook(webhook_url, drop_pending_updates=False)
                await setup_bot_commands(bot)
                logger.info(f"Bot Webhook rejimida ishga tushdi: {webhook_url}")
                await asyncio.Event().wait()
                return
            except Exception as e:
                logger.warning(f"Webhook o'rnatib bo'lmadi ({e}), polling rejimiga o'tilmoqda...")
            finally:
                try:
                    await bot.session.close()
                except Exception:
                    pass

    if not web_started:
        await start_web_server()
    asyncio.create_task(ensure_ai_antigravity_running())
    while True:
        try:
            bot = Bot(
                token=BOT_TOKEN,
                default=DefaultBotProperties(parse_mode=ParseMode.HTML)
            )
            dp = Dispatcher()
            dp.include_router(router)

            await bot.delete_webhook(drop_pending_updates=False)
            await setup_bot_commands(bot)

            logger.info("Bot muvaffaqiyatli ulandi va xabarlarni kutmoqda...")
            await dp.start_polling(bot, handle_signals=False)
        except (KeyboardInterrupt, SystemExit):
            logger.info("Bot to'xtatildi.")
            break
        except Exception as e:
            logger.error(f"Ulanishda xatolik yoki internet uzilishi: {e}. 3 soniyada qayta ulanadi...")
            await asyncio.sleep(3)
        finally:
            try:
                await bot.session.close()
            except Exception:
                pass

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot yakunlandi.")
    finally:
        if _ai_subproc and _ai_subproc.poll() is None:
            try:
                _ai_subproc.terminate()
            except Exception:
                pass
