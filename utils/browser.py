import time
import random
from playwright.sync_api import sync_playwright, Page

def crear_navegador(headless: bool = False):
    """Crea y devuelve el navegador con comportamiento humano."""
    p = sync_playwright().start()
    browser = p.firefox.launch(
        headless=headless,
        args=["--disable-blink-features=AutomationControlled"]
    )
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/122.0.0.0 Safari/537.36",
        viewport={"width": 1280, "height": 800},
    )
    page = context.new_page()

    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    """)

    return p, browser, context, page


def cerrar_navegador(p, browser, context):
    """Cierra todo limpiamente."""
    try:
        context.close()
        browser.close()
        p.stop()
    except Exception:
        pass


def esperar(min_seg: float = 2.0, max_seg: float = 5.0):
    """Delay aleatorio para simular comportamiento humano."""
    time.sleep(random.uniform(min_seg, max_seg))


def tipear_humano(page: Page, selector: str, texto: str):
    """Tipea letra por letra con delays variables, como un humano."""
    page.click(selector)
    for letra in texto:
        page.keyboard.type(letra)
        time.sleep(random.uniform(0.05, 0.18))


def guardar_cookies(context, path: str = "cookies.json"):
    """Guarda las cookies de la sesión para no tener que loguearse cada vez."""
    import json
    cookies = context.cookies()
    with open(path, "w") as f:
        json.dump(cookies, f)
    print(f"[COOKIES] Guardadas en {path}")


def cargar_cookies(context, path: str = "cookies.json"):
    """Carga cookies guardadas previamente."""
    import json
    import os
    if not os.path.exists(path):
        print("[COOKIES] No hay cookies guardadas, hay que loguearse manualmente.")
        return False
    with open(path, "r") as f:
        cookies = json.load(f)
    context.add_cookies(cookies)
    print("[COOKIES] Sesión restaurada.")
    return True