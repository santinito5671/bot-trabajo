# portals/computrabajo.py
from playwright.sync_api import Page
from utils.browser import esperar, tipear_humano
from utils.logger import registrar
from cv_reader import leer_cv, matchear_oferta
from config import BUSQUEDAS, LIMITES, PERFIL

URL_BASE = "https://www.computrabajo.com.ar"

def correr(page: Page):
    cv = leer_cv(PERFIL["cv_path"])
    total_aplicaciones = 0

    for keyword in BUSQUEDAS["computrabajo"]:
        if total_aplicaciones >= LIMITES["max_aplicaciones_por_sesion"]:
            print(f"[LÍMITE] Alcanzaste {LIMITES['max_aplicaciones_por_sesion']} aplicaciones.")
            break

        print(f"\n[BÚSQUEDA] {keyword}")
        aplicaciones = _buscar_y_aplicar(page, keyword, cv, total_aplicaciones)
        total_aplicaciones += aplicaciones

    print(f"\n[FIN] Total aplicaciones enviadas: {total_aplicaciones}")


def _buscar_y_aplicar(page: Page, keyword: str, cv: dict, ya_aplicadas: int) -> int:
    aplicaciones = 0

    page.goto(URL_BASE)
    esperar(2, 4)

    search_input = page.locator("#prof-cat-search-input")
    search_input.click()
    search_input.fill("")
    esperar(0.5, 1)
    tipear_humano(page, "#prof-cat-search-input", keyword)
    esperar(1, 2)

    page.click("#search-button")
    esperar(3, 5)

    links = _recolectar_links(page)
    print(f"[INFO] {len(links)} ofertas encontradas para '{keyword}'")

    for url in links:
        if ya_aplicadas + aplicaciones >= LIMITES["max_aplicaciones_por_sesion"]:
            break

        resultado = _aplicar_a_oferta(page, url, cv)

        if resultado["estado"] == "enviada":
            aplicaciones += 1

        esperar(LIMITES["delay_min"], LIMITES["delay_max"])

    return aplicaciones


def _recolectar_links(page: Page) -> list:
    from utils.logger import obtener_todas

    ya_aplicadas = set()
    for app in obtener_todas():
        ya_aplicadas.add(app.get("url", ""))

    links = []
    ofertas = page.locator("article.box_offer").all()
    print(f"[DEBUG] Total artículos encontrados: {len(ofertas)}")

    for oferta in ofertas:
        titulo = ""
        try:
            titulo = oferta.locator("a.js-o-link").inner_text().strip()
        except Exception:
            pass

        link = oferta.locator("a.js-o-link").get_attribute("href")
        if not link:
            continue

        url_completa = link if link.startswith("http") else URL_BASE + link

        if url_completa in ya_aplicadas:
            print(f"[SKIP] Ya aplicamos antes: '{titulo}'")
            continue

        print(f"[OK] Nueva oferta: '{titulo}'")
        links.append(url_completa)

    return links


def _aplicar_a_oferta(page: Page, url: str, cv: dict) -> dict:
    page.goto(url)
    esperar(2, 4)

    empresa = _extraer_texto(page, "p.fs16.fc_base.mt5") or "Empresa desconocida"
    puesto  = _extraer_texto(page, "h1.fs24") or _extraer_texto(page, "h1") or "Puesto desconocido"

    print(f"[OFERTA] {empresa} — {puesto}")

    descripcion = _extraer_texto(page, "div.box_description") or ""
    match = matchear_oferta(descripcion, cv, titulo=puesto)
    print(f"[MATCH] {match['porcentaje_match']}% — Skills: {match['skills_coincidentes']}")

    if not match["aplicar"]:
        print("[SKIP] Match demasiado bajo, saltando oferta")
        registrar("computrabajo", empresa, puesto, url, "skip_match")
        return {"empresa": empresa, "puesto": puesto, "estado": "skip_match"}

    try:
        page.wait_for_selector("text=Postularme", timeout=8000)
    except Exception:
        print("[ERROR] El botón no cargó a tiempo")
        registrar("computrabajo", empresa, puesto, url, "error")
        return {"empresa": empresa, "puesto": puesto, "estado": "error"}

    boton = page.locator("text=Postularme").first

    if boton.count() == 0:
        print("[ERROR] No se encontró el botón de postularme")
        registrar("computrabajo", empresa, puesto, url, "error")
        return {"empresa": empresa, "puesto": puesto, "estado": "error"}

    href_apply = boton.get_attribute("data-href-offer-apply")
    if href_apply:
        page.goto(href_apply)
        esperar(2, 4)
    else:
        boton.click()
        esperar(2, 4)

    estado = _manejar_preguntas(page, cv)

    registrar("computrabajo", empresa, puesto, url, estado)
    return {"empresa": empresa, "puesto": puesto, "estado": estado}


def _manejar_preguntas(page: Page, cv: dict) -> str:
    esperar(2, 3)

    if _pagina_contiene(page, "postulación enviada") or \
       _pagina_contiene(page, "te postulaste") or \
       _pagina_contiene(page, "aplicación enviada"):
        print("[OK] Postulación enviada sin preguntas")
        return "enviada"

    preguntas = page.locator("div.question, div.form-group, div.apply-question").all()

    if len(preguntas) > 0:
        print(f"[INFO] {len(preguntas)} preguntas adicionales detectadas")
        _responder_preguntas(page, preguntas, cv)

        boton_enviar = page.locator(
            "button[type='submit'], "
            "span.b_primary:has-text('Enviar'), "
            "span.b_primary:has-text('Confirmar'), "
            "span.b_primary:has-text('Postularme')"
        )

        if boton_enviar.count() > 0:
            boton_enviar.first.click()
            esperar(2, 3)
            print("[OK] Postulación enviada con preguntas")
            return "enviada"
        else:
            print("[ERROR] No se encontró botón de enviar tras las preguntas")
            return "error"

    modal_confirmar = page.locator(
        "button:has-text('Confirmar'), "
        "span:has-text('Confirmar postulación')"
    )

    if modal_confirmar.count() > 0:
        modal_confirmar.first.click()
        esperar(2, 3)
        print("[OK] Postulación confirmada via modal")
        return "enviada"

    print("[ERROR] Estado desconocido tras clickear postularme")
    return "error"


def _responder_preguntas(page: Page, preguntas: list, cv: dict):
    respuestas_default = {
        "experiencia":    "Sí, cuento con experiencia en el área.",
        "disponibilidad": "Disponibilidad inmediata.",
        "pretension":     PERFIL["pretension_salarial"],
        "ingles":         "Nivel B2 certificado (IELTS).",
        "conocimientos":  f"Manejo de {', '.join(cv['skills']['frontend'][:3])} "
                          f"y {', '.join(cv['skills']['backend'][:3])}.",
        "default":        "Sí, estoy interesado en la posición.",
    }

    for pregunta in preguntas:
        texto_pregunta = pregunta.inner_text().lower()

        if "experiencia" in texto_pregunta:
            respuesta = respuestas_default["experiencia"]
        elif "disponib" in texto_pregunta:
            respuesta = respuestas_default["disponibilidad"]
        elif "pretens" in texto_pregunta or "salar" in texto_pregunta:
            respuesta = respuestas_default["pretension"]
        elif "ingl" in texto_pregunta:
            respuesta = respuestas_default["ingles"]
        elif "conocim" in texto_pregunta or "tecno" in texto_pregunta:
            respuesta = respuestas_default["conocimientos"]
        else:
            respuesta = respuestas_default["default"]

        campo = pregunta.locator("input[type='text'], textarea")
        if campo.count() > 0:
            campo.first.click()
            esperar(0.3, 0.8)
            campo.first.fill(respuesta)
            esperar(0.5, 1)

        radio_si = pregunta.locator(
            "input[type='radio'][value='1'], "
            "input[type='radio'][value='si'], "
            "input[type='radio'][value='yes']"
        )
        if radio_si.count() > 0:
            radio_si.first.click()
            esperar(0.3, 0.8)


def _extraer_texto(page: Page, selector: str) -> str:
    try:
        elemento = page.locator(selector).first
        if elemento.count() > 0:
            return elemento.inner_text().strip()
    except Exception:
        pass
    return ""


def _pagina_contiene(page: Page, texto: str) -> bool:
    return texto.lower() in page.content().lower()