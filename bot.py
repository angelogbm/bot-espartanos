import os
import time
import threading
import requests
from bs4 import BeautifulSoup
from flask import Flask

# --- CONFIGURACIÓN ---
WEBHOOK_URL = "https://discord.com/api/webhooks/1584074001997897758/pcv8EePrkLo9DgE2wEjMuXvYoe4VQ5fbwAMHFsqMd05fKzEdymymr7wxG6mp9oOtk6bH"
URL_GUILD = "https://primibia.com/guild?name=Espartanos&world=Antiqua"

# 1. Elige cuál plataforma creaste ("zenrows" o "scraperapi")
PROVEEDOR = "zenrows" 

# 2. Pega aquí la API Key que copiaste
API_KEY = "b72181fca8d97b6fc223fe590ec054e72c309361"

# 3. Tiempo entre revisiones en segundos (300 = 5 minutos, para ahorrar créditos)
INTERVALO_SEGUNDOS = 300

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot Espartanos activo", 200

def enviar_discord(mensaje):
    try:
        requests.post(WEBHOOK_URL, json={"content": mensaje[:1900]}, timeout=10)
    except Exception:
        pass

def obtener_html_protegido():
    if PROVEEDOR.lower() == "zenrows":
        params = {
            "url": URL_GUILD,
            "apikey": API_KEY,
            "js_render": "true",
            "premium_proxy": "true",
        }
        return requests.get("https://zenrows.com", params=params, timeout=45)
    else:
        params = {
            "api_key": API_KEY,
            "url": URL_GUILD,
            "render": "true",
            "premium": "true",
        }
        return requests.get("https://scraperapi.com", params=params, timeout=45)

def rastrear_guild():
    conectados_antes = set()
    primera_vez = True

    enviar_discord(f"🤖 **Voz espartana:** Conectando a Primibia mediante {PROVEEDOR}...")

    while True:
        try:
            r = obtener_html_protegido()

            if r.status_code != 200 or "Just a moment" in r.text:
                if primera_vez:
                    enviar_discord(f"⚠️ El puente respondió con código `{r.status_code}`. Revisa tu API Key o créditos.")
                time.sleep(INTERVALO_SEGUNDOS)
                continue

            sopa = BeautifulSoup(r.text, "html.parser")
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
                    enviar_discord(f"✅ **¡Cloudflare superado! Conectados ahora en Espartanos:** {lista}")
                else:
                    muestra = sopa.get_text(" | ", strip=True)[:400]
                    enviar_discord(f"✅ **Página cargada (200 OK)**, pero 0 detectados. Muestra del texto: ```{muestra}```")
                primera_vez = False
            else:
                for pj in (conectados_ahora - conectados_antes):
                    enviar_discord(f"🟢 **{pj}** (Espartanos) se ha conectado a Antiqua.")
                for pj in (conectados_antes - conectados_ahora):
                    enviar_discord(f"🔴 **{pj}** (Espartanos) se ha desconectado.")

            conectados_antes = conectados_ahora

        except Exception as e:
            if primera_vez:
                enviar_discord(f"❌ Error al conectar: `{e}`")

        time.sleep(INTERVALO_SEGUNDOS)

if __name__ == "__main__":
    hilo = threading.Thread(target=rastrear_guild, daemon=True)
    hilo.start()
    puerto = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=puerto)
