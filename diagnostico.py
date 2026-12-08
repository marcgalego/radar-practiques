"""
Radar Pràctiques - Script de diagnóstico
Comprueba qué devuelve el portal de empleo de cada empresa y qué
plataforma de selección (ATS) usa, para decidir cómo leer cada una.
Se ejecuta en GitHub Actions y genera diagnostico.md
"""
import json
import os
import re
import time

import requests
from bs4 import BeautifulSoup

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"}
TIMEOUT = 25

# Direcciones candidatas por fuente. Algunas son suposiciones:
# el diagnóstico sirve precisamente para ver cuáles responden.
FUENTES = {
    "Deloitte": [
        "https://www.deloitte.com/es/es/careers.html",
        "https://www2.deloitte.com/es/es/careers.html",
        "https://jobs.deloitte.es/",
    ],
    "PwC": [
        "https://www.pwc.es/es/empleo.html",
        "https://pwc.wd3.myworkdayjobs.com/Global_Experienced_Careers",
        "https://pwc.wd3.myworkdayjobs.com/Global_Campus_Careers",
    ],
    "EY": [
        "https://careers.ey.com/ey/search/?locationsearch=Barcelona",
        "https://www.ey.com/es_es/careers",
    ],
    "KPMG": [
        "https://kpmg.com/es/es/home/carreras.html",
        "https://kpmg.com/es/es/carreras.html",
    ],
    "Accenture": [
        "https://www.accenture.com/es-es/careers/jobsearch?jk=pr%C3%A1cticas&sb=1&vw=0&is_rj=0&pg=1",
        "https://www.accenture.com/es-es/careers",
    ],
    "Sii": [
        "https://sii-group.com/es-ES/careers",
        "https://www.sii-group.com/es-ES",
    ],
    "NTT DATA": [
        "https://careers.emeal.nttdata.com/",
        "https://es.nttdata.com/careers",
    ],
    "Capgemini": [
        "https://www.capgemini.com/es-es/carreras/encuentra-tu-oferta/",
        "https://www.capgemini.com/es-es/carreras/",
    ],
    "Minsait": [
        "https://careers.indracompany.com/",
        "https://www.minsait.com/es/talento",
    ],
    "UPC FIB": [
        "https://borsapractiques.fib.upc.edu/en/ofertes_ltd",
    ],
    "UPC ETSETB": [
        "https://telecos.upc.edu/ca/empreses",
        "https://telecos.upc.edu/ca/estudiants/practiques-en-empreses",
    ],
}

# Huellas de plataformas de selección conocidas
ATS = {
    "Workday": r"myworkdayjobs\.com|myworkdaysite\.com",
    "SuccessFactors": r"successfactors|jobs\.sap\.com|career\d*\.successfactors",
    "Greenhouse": r"greenhouse\.io",
    "Lever": r"lever\.co",
    "SmartRecruiters": r"smartrecruiters\.com",
    "iCIMS": r"icims\.com",
    "Taleo": r"taleo\.net",
    "Avature": r"avature\.net",
    "Phenom": r"phenompeople|phenom\.com|cdn\.phenom",
    "Eightfold": r"eightfold\.ai",
    "Teamtailor": r"teamtailor",
    "Personio": r"personio",
}

PALABRAS = ["barcelona", "práctica", "practica", "becari", "intern",
            "trainee", "ciberseguridad", "cybersecurity", "redes", "network"]

RE_WORKDAY = re.compile(
    r"https?://([a-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([A-Za-z0-9_-]+)")


def probar_url(url):
    r = {"url": url}
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
        texto = resp.text or ""
        r["estado"] = resp.status_code
        r["final"] = resp.url
        r["tipo"] = resp.headers.get("content-type", "")[:40]
        r["bytes"] = len(texto)
        try:
            t = BeautifulSoup(texto, "html.parser").title
            r["titulo"] = (t.get_text(strip=True)[:70] if t else "")
        except Exception:
            r["titulo"] = ""
        bajo = texto.lower()
        r["ats"] = [n for n, p in ATS.items() if re.search(p, bajo)]
        r["palabras"] = {p: bajo.count(p) for p in PALABRAS if bajo.count(p)}
        r["workday"] = sorted(set(RE_WORKDAY.findall(texto + " " + resp.url)))
        r["bloqueo"] = bool(re.search(r"captcha|cloudflare|access denied|are you a robot", bajo))
    except Exception as e:
        r["error"] = f"{type(e).__name__}: {str(e)[:120]}"
    return r


def probar_workday(tenant, wd, sitio):
    """Workday expone un JSON interno que usa su propia web."""
    url = f"https://{tenant}.{wd}.myworkdayjobs.com/wday/cxs/{tenant}/{sitio}/jobs"
    cuerpo = {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": "Barcelona"}
    try:
        resp = requests.post(url, json=cuerpo, timeout=TIMEOUT,
                             headers={**HEADERS, "Content-Type": "application/json",
                                      "Accept": "application/json"})
        if resp.status_code != 200:
            return f"{url} -> HTTP {resp.status_code}"
        datos = resp.json()
        ejemplos = [p.get("title", "") for p in datos.get("jobPostings", [])[:3]]
        return f"{url} -> OK, total={datos.get('total')} | ej: {ejemplos}"
    except Exception as e:
        return f"{url} -> {type(e).__name__}: {str(e)[:100]}"


def main():
    lineas = ["# Diagnóstico de fuentes - Radar Pràctiques", ""]
    resumen = []
    for empresa, urls in FUENTES.items():
        lineas.append(f"## {empresa}")
        mejor = "❌"
        for url in urls:
            r = probar_url(url)
            if "error" in r:
                lineas.append(f"- `{url}` → **ERROR** {r['error']}")
                continue
            lineas.append(
                f"- `{url}` → HTTP **{r['estado']}** | {r['bytes']} bytes | {r['tipo']} | "
                f"título: _{r['titulo']}_")
            if r["final"] != url:
                lineas.append(f"  - redirige a: `{r['final']}`")
            if r["ats"]:
                lineas.append(f"  - plataforma detectada: **{', '.join(r['ats'])}**")
            if r["palabras"]:
                lineas.append(f"  - palabras clave en la página: {r['palabras']}")
            if r["bloqueo"]:
                lineas.append("  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)")
            for tenant, wd, sitio in r["workday"][:3]:
                lineas.append(f"  - Workday JSON: {probar_workday(tenant, wd, sitio)}")
            if r["estado"] == 200 and r["bytes"] > 2000 and mejor == "❌":
                mejor = "⚠️ bloqueo" if r["bloqueo"] else "✅"
            time.sleep(1.5)
        resumen.append(f"| {empresa} | {mejor} |")
        lineas.append("")

    salida = (["# Resumen", "", "| Fuente | Responde |", "|---|---|"] + resumen
              + ["", "---", ""] + lineas)
    md = "\n".join(salida)
    with open("diagnostico.md", "w", encoding="utf-8") as f:
        f.write(md)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(md)
    print(md)


if __name__ == "__main__":
    main()
