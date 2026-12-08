"""
Radar Pràctiques - Script de diagnóstico (v2)
1. Prueba los buscadores de empleo conocidos de cada fuente.
2. En las webs generales, busca enlaces que lleven al buscador de ofertas.
3. Reintenta Workday (PwC, Accenture) con pausas y cabeceras de navegador.
4. Comprueba que se pueden leer las ofertas de las bolsas UPC (FIB y ETSETB).
Genera diagnostico.md y el resumen en GitHub Actions.
"""
import os
import re
import time
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HEADERS = {"User-Agent": UA,
           "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
           "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"}
TIMEOUT = 25

# Buscadores de ofertas (directos) y webs generales donde buscar enlaces
FUENTES = {
    "Deloitte": {
        "buscar_enlaces": ["https://www.deloitte.com/es/es/careers.html"],
        "directas": [],
    },
    "KPMG": {
        "buscar_enlaces": ["https://kpmg.com/es/es/carreras.html",
                           "https://kpmg.com/es/es/carreras/estudiantes-recien-graduados.html"],
        "directas": [],
    },
    "EY": {
        "buscar_enlaces": [],
        "directas": ["https://careers.ey.com/ey/search/?locationsearch=Barcelona&q=pr%C3%A1cticas"],
    },
    "Sii": {
        "buscar_enlaces": ["https://sii-group.com/es-ES", "https://sii-group.com/es-ES/"],
        "directas": [],
    },
    "Capgemini": {
        "buscar_enlaces": ["https://www.capgemini.com/es-es/careers/"],
        "directas": ["https://www.capgemini.com/es-es/talento/trabaja-en-capgemini/busqueda-de-empleo/?location=Barcelona"],
    },
    "Minsait": {
        "buscar_enlaces": [],
        "directas": ["https://www.careers-page.com/minsait"],
    },
    "NTT DATA": {
        "buscar_enlaces": [],
        "directas": ["https://careers.emeal.nttdata.com/s/?language=es"],
    },
}

WORKDAY = {
    "PwC": [("pwc", "wd3", "Global_Campus_Careers"),
            ("pwc", "wd3", "Global_Experienced_Careers")],
    "Accenture": [("accenture", "wd103", "AccentureCareers")],
}

BOLSAS_UPC = {
    "UPC FIB": "https://borsapractiques.fib.upc.edu/en/ofertes_ltd",
    "UPC ETSETB": "https://borsapractiques.etsetb.upc.edu/en/ofertes_ltd",
}

ATS = {
    "Workday": r"myworkdayjobs\.com|myworkdaysite\.com",
    "SuccessFactors": r"successfactors|jobs\.sap\.com|rmkcdn\.successfactors",
    "Greenhouse": r"greenhouse\.io", "Lever": r"jobs\.lever\.co",
    "SmartRecruiters": r"smartrecruiters\.com", "iCIMS": r"icims\.com",
    "Taleo": r"taleo\.net", "Avature": r"avature\.net",
    "Phenom": r"phenompeople|cdn\.phenom", "Eightfold": r"eightfold\.ai",
    "Teamtailor": r"teamtailor", "Personio": r"personio",
    "Recruitee": r"recruitee", "careers-page": r"careers-page\.com",
}

# Texto o dirección de enlace que suele llevar al buscador de ofertas
RE_ENLACE = re.compile(
    r"ofertas|empleo|vacantes|job|career|carrera|trabaja|talent|apply|search|"
    r"oportunidad|posiciones|students|estudiantes|becas|pr[aá]cticas", re.I)

PALABRAS = ["barcelona", "prácticas", "practicas", "becari", "beca", "intern",
            "trainee", "ciberseguridad", "cybersecurity", "redes", "network"]


def get(url):
    return requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)


def bloqueado(resp, texto):
    bajo = texto.lower()
    if resp.status_code in (403, 429, 503):
        return True
    return bool(re.search(r"<title>[^<]*(just a moment|access denied|attention required)", bajo))


def describir(url):
    """Devuelve líneas markdown describiendo la respuesta de una URL."""
    out = []
    try:
        resp = get(url)
        texto = resp.text or ""
        bajo = texto.lower()
        sopa = BeautifulSoup(texto, "html.parser")
        titulo = sopa.title.get_text(strip=True)[:70] if sopa.title else ""
        out.append(f"- `{url}` → HTTP **{resp.status_code}** | {len(texto)} bytes | título: _{titulo}_")
        if resp.url != url:
            out.append(f"  - redirige a: `{resp.url}`")
        ats = [n for n, p in ATS.items() if re.search(p, bajo)]
        if ats:
            out.append(f"  - plataforma detectada: **{', '.join(ats)}**")
        pal = {p: bajo.count(p) for p in PALABRAS if bajo.count(p)}
        if pal:
            out.append(f"  - palabras clave: {pal}")
        if bloqueado(resp, texto):
            out.append("  - ⚠️ bloqueo o límite de peticiones")
        return out, resp, sopa
    except Exception as e:
        out.append(f"- `{url}` → **ERROR** {type(e).__name__}: {str(e)[:120]}")
        return out, None, None


def enlaces_candidatos(sopa, base):
    """Enlaces cuyo texto o dirección sugiere un buscador de ofertas."""
    vistos, res = set(), []
    dominio_base = urlparse(base).netloc
    for a in sopa.find_all("a", href=True):
        href = urljoin(base, a["href"].strip())
        if not href.startswith("http") or href in vistos:
            continue
        texto = a.get_text(" ", strip=True)[:60]
        if RE_ENLACE.search(texto) or RE_ENLACE.search(href):
            vistos.add(href)
            externo = urlparse(href).netloc != dominio_base
            # Priorizar enlaces a otros dominios (suelen ser el portal de empleo)
            res.append((0 if externo else 1, texto, href))
    res.sort()
    return res[:25]


def probar_workday(tenant, wd, sitio):
    base = f"https://{tenant}.{wd}.myworkdayjobs.com"
    url = f"{base}/wday/cxs/{tenant}/{sitio}/jobs"
    cab = {**HEADERS, "Content-Type": "application/json", "Accept": "application/json",
           "Origin": base, "Referer": f"{base}/{sitio}"}
    s = requests.Session()
    lineas = []
    try:
        # Visitar primero la página para obtener cookies, como un navegador
        r0 = s.get(f"{base}/{sitio}", headers=HEADERS, timeout=TIMEOUT)
        lineas.append(f"  - página: HTTP {r0.status_code}")
        for intento in range(3):
            time.sleep(5 * (intento + 1))
            r = s.post(url, json={"appliedFacets": {}, "limit": 20, "offset": 0,
                                  "searchText": "Barcelona"}, headers=cab, timeout=TIMEOUT)
            if r.status_code == 200:
                d = r.json()
                ej = [p.get("title", "") for p in d.get("jobPostings", [])[:3]]
                lineas.append(f"  - JSON intento {intento+1}: ✅ total={d.get('total')} | ej: {ej}")
                return True, lineas
            lineas.append(f"  - JSON intento {intento+1}: HTTP {r.status_code} "
                          f"(Retry-After: {r.headers.get('Retry-After')})")
    except Exception as e:
        lineas.append(f"  - ERROR {type(e).__name__}: {str(e)[:100]}")
    return False, lineas


def probar_bolsa_upc(url):
    """Intenta extraer la tabla de ofertas de la bolsa UPC."""
    lineas = []
    try:
        resp = get(url)
        sopa = BeautifulSoup(resp.text, "html.parser")
        filas = sopa.select("table tbody tr")
        ofertas = []
        for f in filas:
            celdas = [c.get_text(" ", strip=True) for c in f.find_all("td")]
            enlace = f.find("a", href=True)
            if enlace:
                ofertas.append((celdas, urljoin(url, enlace["href"])))
        paginas = len(sopa.select("ul.pagination li, nav.pager li"))
        lineas.append(f"- `{url}` → HTTP **{resp.status_code}** | filas en tabla: **{len(ofertas)}** "
                      f"| elementos de paginación: {paginas}")
        for celdas, href in ofertas[:5]:
            lineas.append(f"  - {' | '.join(celdas)} → `{href}`")
        return len(ofertas) > 0, lineas
    except Exception as e:
        lineas.append(f"- `{url}` → **ERROR** {type(e).__name__}: {str(e)[:120]}")
        return False, lineas


def main():
    detalle, resumen = [], []

    for empresa, cfg in FUENTES.items():
        detalle.append(f"## {empresa}")
        estado = "❌"
        for url in cfg["directas"]:
            lin, resp, _ = describir(url)
            detalle += lin
            if resp is not None and resp.status_code == 200 and not bloqueado(resp, resp.text):
                estado = "✅ buscador responde"
            time.sleep(2)
        for url in cfg["buscar_enlaces"]:
            lin, resp, sopa = describir(url)
            detalle += lin
            if sopa is not None:
                cands = enlaces_candidatos(sopa, resp.url)
                if cands:
                    detalle.append("  - **enlaces candidatos a buscador de ofertas:**")
                    for _, txt, href in cands:
                        detalle.append(f"    - _{txt or '(sin texto)'}_ → `{href}`")
                    if estado == "❌":
                        estado = "🔎 enlaces encontrados"
            time.sleep(2)
        resumen.append(f"| {empresa} | {estado} |")
        detalle.append("")

    for empresa, sitios in WORKDAY.items():
        detalle.append(f"## {empresa} (Workday)")
        estado = "❌ bloqueado"
        for tenant, wd, sitio in sitios:
            detalle.append(f"- {tenant}.{wd} / {sitio}")
            ok, lin = probar_workday(tenant, wd, sitio)
            detalle += lin
            if ok:
                estado = "✅ JSON OK"
                break
        resumen.append(f"| {empresa} | {estado} |")
        detalle.append("")

    for nombre, url in BOLSAS_UPC.items():
        detalle.append(f"## {nombre}")
        ok, lin = probar_bolsa_upc(url)
        detalle += lin
        resumen.append(f"| {nombre} | {'✅ ofertas extraídas' if ok else '❌'} |")
        detalle.append("")
        time.sleep(2)

    md = "\n".join(["# Resumen (v2)", "", "| Fuente | Resultado |", "|---|---|"]
                   + resumen + ["", "---", "", "# Detalle", ""] + detalle)
    with open("diagnostico.md", "w", encoding="utf-8") as f:
        f.write(md)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(md)
    print(md)


if __name__ == "__main__":
    main()
