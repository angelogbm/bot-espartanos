import os
import time
import threading
import requests
from bs4 import BeautifulSoup
from flask import Flask

# --- CONFIGURACIÓN ---
WEBHOOK_URL = "https://discord.com/api/webhooks/1584074001997897758/pcv8EePrkLo9DgE2wEjMuXvYoe4VQ5fbwAMHFsqMd05fKzEdymymr7wxG6mp9oOtk6bH"
URL_GUILD = "https://primibia.com/guild?name=Espartanos&world=Antiqua"

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot Espartanos activo", 200

def enviar_discord(mensaje):
    try:
        r = requests.post(WEBHOOK_URL, json={"content": mensaje}, timeout=10)
        print(f"Discord respondió: {r.status_code}", flush=True)
    except Exception as e:
        print(f"Error enviando a Discord: {e}", flush=True)

def rastrear_guild():
    conectados_antes = set()
    primera_vez = True
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    print("Iniciando rastreo de Espartanos en Primibia (Antiqua)...", flush=True)
    enviar_discord("🤖 **Voz espartana activa:** Revisando miembros conectados en Antiqua...")

    while True:
        try:
            respuesta = requests.get(URL_GUILD, headers=headers, timeout=15)
            print(f"Web Primibia -> Código: {respuesta.status_code} | Tamaño HTML: {len(respuesta.text)}", flush=True)

            sopa = BeautifulSoup(respuesta.text, "html.parser")
            conectados_ahora = set()

            # 1. Buscar en tablas tradicionales (<tr>)
            filas = sopa.find_all("tr")
            for fila in filas:
                texto_fila = fila.get_text(" ", strip=True)
                html_fila = str(fila).lower()

                es_online = (
                    ("online" in texto_fila.lower() and "offline" not in texto_fila.lower())
                    or "green" in html_fila
                    or "emerald" in html_fila
                    or "●" in texto_fila
                )

                if es_online:
                    for enlace in fila.find_all("a"):
                        href = enlace.get("href", "").lower()
                        if "character" in href or "player" in href or "name=" in href:
                            nombre = enlace.get_text(strip=True)
                            if nombre:
                                conectados_ahora.add(nombre)

            # 2. Si no hubo filas <tr>, buscar en contenedores modernos (<div>)
            if not filas:
                for bloque in sopa.find_all(["div", "li"]):
                    texto_b = bloque.get_text(" ", strip=True)
                    html_b = str(bloque).lower()
                    if len(texto_b) < 120 and ("online" in texto_b.lower() and "offline" not in texto_b.lower() or "green" in html_b):
                        for enlace in bloque.find_all("a"):
                            href = enlace.get("href", "").lower()
                            if "character" in href or "player" in href or "name=" in href:
                                nombre = enlace.get_text(strip=True)
                                if nombre:
                                    conectados_ahora.add(nombre)

            print(f"Filas <tr>: {len(filas)} | Conectados detectados: {list(conectados_ahora)}", flush=True)

            # Diagnóstico si la lista sale vacía
            if not conectados_ahora:
                texto_visible = sopa.get_text(" | ", strip=True)[:350]
                print(f"Vista previa del texto web: {texto_visible}", flush=True)

            if primera_vez:
                if conectados_ahora:
                    lista = ", ".join(sorted(conectados_ahora))
                    enviar_discord(f"📋 **Conectados ahora en Espartanos:** {lista}")
                primera_vez = False
            else:
                for pj in (conectados_ahora - conectados_antes):
                    enviar_discord(f"🟢 **{pj}** (Espartanos) se ha conectado a Antiqua.")
                for pj in (conectados_antes - conectados_ahora):
                    enviar_discord(f"🔴 **{pj}** (Espartanos) se ha desconectado.")

            conectados_antes = conectados_ahora

        except Exception as e:
            print(f"Error al consultar Primibia: {e}", flush=True)

        time.sleep(60)

if __name__ == "__main__":
    hilo = threading.Thread(target=rastrear_guild, daemon=True)
    hilo.start()
    puerto = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=puerto)
