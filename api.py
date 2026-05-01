import json
import os
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_methods=["*"],
    allow_headers=["*"],
)

ARCHIVO = "aplicaciones.json"

clientes: list[WebSocket] = []

def _cargar_aplicaciones() -> list:
    if not os.path.exists(ARCHIVO):
        return []
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/aplicaciones")
def get_aplicaciones():
    return _cargar_aplicaciones()


@app.get("/stats")
def get_stats():
    apps = _cargar_aplicaciones()
    return {
        "total":       len(apps),
        "enviadas":    len([a for a in apps if a["estado"] == "enviada"]),
        "skip_match":  len([a for a in apps if a["estado"] == "skip_match"]),
        "errores":     len([a for a in apps if a["estado"] == "error"]),
    }


@app.post("/bot/iniciar")
async def iniciar_bot():
    asyncio.create_task(_correr_bot())
    return {"mensaje": "Bot iniciado"}

async def _correr_bot():
    import subprocess
    proceso = await asyncio.create_subprocess_exec(
        "python", "main.py",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    async for linea in proceso.stdout:
        texto = linea.decode("utf-8").strip()
        await _broadcast(texto)

@app.websocket("/ws/logs")
async def websocket_logs(ws: WebSocket):
    await ws.accept()
    clientes.append(ws)
    try:
        while True:
            await ws.receive_text()  
    except WebSocketDisconnect:
        clientes.remove(ws)

async def _broadcast(mensaje: str):
    for cliente in clientes:
        try:
            await cliente.send_text(mensaje)
        except Exception:
            pass