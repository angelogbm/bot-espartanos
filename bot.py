import os
import time
import threading
import cloudscraper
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
        requests.post(WEBHOOK_URL, json={"content": mensaje[:1900]}, timeout=10)
    except Exception:
        pass

def rastrear_guild():
    conectados_antes = set()
    primera_vez = True
    scraper = cloudscraper.create_scraper(browser={"browser": "chrome", "platform": "windows", "mobile": False})

    enviar_discord("🤖 **Voz espartana:** Probando acceso con bypass de Cloudflare...")

    while True:
        try:
            r = scraper.get(URL_GUILD, timeout=20)
            sopa = BeautifulSoup(r.text, "html.parser")

            if r.status_code != 200 or "Just a moment" in r.text:
                if primera_vez:
                    enviar_discord(f"⚠️ Cloudflare bloqueó el intento (`{r.status_code}`). Reintentando en 60s...")
                time.sleep(60)
                continue

            conectados_ahora = set()
            for fila in sopa.find_all(["tr", "div"]):
                texto = fila.get_text(" ", strip=True)
                html = str(fila).lower()
                if len(texto) < 150 and (("online" in texto.lower() and "offline" not in texto.lower()) or "green" in html or "emerald" in html):
                    for a in fila.find_all("a"):
                        href = a.get("href", "").lower()
                        if "character" in href or "player" in href or "name=" in href:
                            nombre = a.get_text(strip=True)
                            if nombre:
                                conectados_ahora.add(nombre)

            if primera_vez:
                if conectados_ahora:
                    lista = ", ".join(sorted(conectados_ahora))
                    enviar_discord(f"✅ **¡Conexión exitosa! Conectados en Espartanos:** {lista}")
                else:
                    muestra = sopa.get_text(" | ", strip=True)[:400]
                    enviar_discord(f"✅ **Cloudflare superado (200 OK)**, pero 0 detectados. Texto web: ```{muestra}```")
                primera_vez = False
            else:
                for pj in (conectados_ahora - conectados_antes):
                    enviar_discord(f"🟢 **{pj}** (Espartanos) se ha conectado a Antiqua.")
                for pj in (conectados_antes - conectados_ahora):
                    enviar_discord(f"🔴 **{pj}** (Espartanos) se ha desconectado.")

            conectados_antes = conectados_ahora

        except Exception as e:
            if primera_vez:
                enviar_discord(f"❌ Error: `{e}`")
            time.sleep(60)

        time.sleep(60)

if __name__ == "__main__":
    hilo = threading.Thread(target=rastrear_guild, daemon=True)
    hilo.start()
    puerto = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=puerto)
