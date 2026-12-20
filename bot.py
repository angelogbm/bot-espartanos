import os
import time
import threading
import requests
from bs4 import BeautifulSoup
from flask import Flask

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

def diagnostico():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        r = requests.get(URL_GUILD, headers=headers, timeout=15)
        sopa = BeautifulSoup(r.text, "html.parser")
        texto = sopa.get_text(" ", strip=True)[:500]
        next_data = sopa.find("script", id="__NEXT_DATA__")
        tiene_json = "Sí (__NEXT_DATA__)" if next_data else "No"
        
        enviar_discord(
            f"🔍 **Diagnóstico Primibia:**\n"
            f"- **Código HTTP:** `{r.status_code}`\n"
            f"- **Tamaño HTML:** `{len(r.text)} bytes`\n"
            f"- **Datos internos Next.js:** `{tiene_json}`\n"
            f"- **Texto recibido:** ```{texto}```"
        )
    except Exception as e:
        enviar_discord(f"❌ **Error de conexión:** `{e}`")

    while True:
        time.sleep(60)

if __name__ == "__main__":
    hilo = threading.Thread(target=diagnostico, daemon=True)
    hilo.start()
    puerto = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=puerto)
