import json
import os
from datetime import datetime

ARCHIVO = "aplicaciones.json"

def _cargar() -> list:
    if not os.path.exists(ARCHIVO):
        return []
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        return json.load(f)

def _guardar(datos: list):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)

def registrar (portal:str, empresa:str, puesto:str, url:str, estado: str):
    datos = _cargar()
    datos.append({
        "id": len(datos) + 1,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "portal": portal,
        "empresa": empresa,
        "puesto": puesto,
        "url": url,
        "estado": estado,   
    })
    _guardar (datos)
    print (f"[{estado.upper()}]{empresa}-{puesto}")
    _guardar(datos)
    print(f"[{estado.upper()}] {empresa} - {puesto}")

def obtener_todas() -> list:   
    return _cargar()
