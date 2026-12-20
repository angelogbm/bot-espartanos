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

def rastrear_guild():
    conectados_antes = set()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    print("Iniciando rastreo de la guild Espartanos en Primibia (Antiqua)...")

    while True:
        try:
            respuesta = requests.get(URL_GUILD, headers=headers, timeout=15)
            if respuesta.status_code != 200:
                print(f"Aviso: La web respondió con código {respuesta.status_code}")

            sopa = BeautifulSoup(respuesta.text, "html.parser")
            conectados_ahora = set()

            for fila in sopa.find_all("tr"):
                texto_fila = fila.get_text(" ", strip=True)
                html_fila = str(fila).lower()

                es_online = (
                    ("online" in texto_fila.lower() and "offline" not in texto_fila.lower())
                    or "text-green" in html_fila
                    or "bg-green" in html_fila
                    or "status-online" in html_fila
                )

                if es_online:
                    enlaces = fila.find_all("a")
                    if enlaces:
                        for enlace in enlaces:
                            href = enlace.get("href", "").lower()
                            if "character" in href or "player" in href or "name=" in href:
                                nombre_pj = enlace.get_text(strip=True)
                                if nombre_pj:
                                    conectados_ahora.add(nombre_pj)
                    else:
                        celdas = [td.get_text(strip=True) for td in fila.find_all("td") if td.get_text(strip=True)]
                        if len(celdas) >= 2:
                            conectados_ahora.add(celdas[1])

            print(f"Conectados detectados ahora: {list(conectados_ahora)}")

            entraron = conectados_ahora - conectados_antes
            salieron = conectados_antes - conectados_ahora

            for pj in entraron:
                requests.post(WEBHOOK_URL, json={"content": f"🟢 **{pj}** (Espartanos) se ha conectado a Antiqua."})

            for pj in salieron:
                requests.post(WEBHOOK_URL, json={"content": f"🔴 **{pj}** (Espartanos) se ha desconectado."})

            conectados_antes = conectados_ahora

        except Exception as e:
            print(f"Error al consultar Primibia: {e}")

        time.sleep(60)

if __name__ == "__main__":
    hilo = threading.Thread(target=rastrear_guild, daemon=True)
    hilo.start()
    puerto = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=puerto)
