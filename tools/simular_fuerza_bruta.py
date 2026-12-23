"""Simula un ataque de fuerza bruta contra el inicio de sesión de NUESTRA PROPIA aplicación.

Uso:  python tools/simular_fuerza_bruta.py https://TU-APP.onrender.com [usuario] [intentos]
Solo contra el sistema del equipo (regla del proyecto). Usa claves inventadas que no existen.
"""
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar

base = sys.argv[1].rstrip("/")
usuario = sys.argv[2] if len(sys.argv) > 2 else "paciente1"
intentos = int(sys.argv[3]) if len(sys.argv) > 3 else 10

cookies = CookieJar()
abrir = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies)).open

html = abrir(base + "/login", timeout=60).read().decode()
token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html).group(1)

for n in range(1, intentos + 1):
    datos = urllib.parse.urlencode({"usuario": usuario, "clave": f"intento-inventado-{n:03d}", "csrf_token": token}).encode()
    try:
        # Sobre HTTPS, Flask-WTF exige la cabecera Referer; un navegador real la envía siempre.
        peticion = urllib.request.Request(base + "/login", data=datos, headers={"Referer": base + "/login"})
        codigo = abrir(peticion, timeout=60).status
    except urllib.error.HTTPError as e:
        codigo = e.code
    print(f"intento {n:02d}: HTTP {codigo}")
