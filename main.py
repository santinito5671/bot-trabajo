from utils.browser import crear_navegador, cerrar_navegador, guardar_cookies, cargar_cookies
from portals import computrabajo

def main():
    p, browser, context, page = crear_navegador(headless=False)

    
    page.goto("https://www.computrabajo.com.ar")
    input("[LOGIN] Logueate en el navegador y después presioná ENTER acá → ")
    guardar_cookies(context, "cookies.json")

    print("\n[BOT] Iniciando búsqueda en Computrabajo...")
    computrabajo.correr(page)

    cerrar_navegador(p, browser, context)
    print("\n[FIN] Bot terminado.")

if __name__ == "__main__":
    main()