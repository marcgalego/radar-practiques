# Resumen

| Fuente | Responde |
|---|---|
| Deloitte | ✅ |
| PwC | ❌ |
| EY | ✅ |
| KPMG | ✅ |
| Accenture | ⚠️ bloqueo |
| Sii | ❌ |
| NTT DATA | ⚠️ bloqueo |
| Capgemini | ❌ |
| Minsait | ✅ |
| UPC FIB | ⚠️ bloqueo |
| UPC ETSETB | ✅ |

---

# Diagnóstico de fuentes - Radar Pràctiques

## Deloitte
- `https://www.deloitte.com/es/es/careers.html` → HTTP **200** | 300077 bytes | text/html;charset=utf-8 | título: _Carreras profesionales | Deloitte Global_
  - palabras clave en la página: {'práctica': 3, 'practica': 2, 'intern': 5, 'ciberseguridad': 3, 'redes': 2, 'network': 5}
- `https://www2.deloitte.com/es/es/careers.html` → HTTP **200** | 300077 bytes | text/html;charset=utf-8 | título: _Carreras profesionales | Deloitte Global_
  - redirige a: `https://www.deloitte.com/es/es/careers.html`
  - palabras clave en la página: {'práctica': 3, 'practica': 2, 'intern': 5, 'ciberseguridad': 3, 'redes': 2, 'network': 5}
- `https://jobs.deloitte.es/` → **ERROR** ConnectionError: HTTPSConnectionPool(host='jobs.deloitte.es', port=443): Max retries exceeded with url: / (Caused by NameResolutionError(

## PwC
- `https://www.pwc.es/es/empleo.html` → HTTP **403** | 384 bytes | text/html | título: _Access Denied_
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)
- `https://pwc.wd3.myworkdayjobs.com/Global_Experienced_Careers` → HTTP **429** | 28322 bytes | text/html; charset=UTF-8 | título: __
  - plataforma detectada: **Workday**
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)
  - Workday JSON: https://pwc.wd3.myworkdayjobs.com/wday/cxs/pwc/Global_Experienced_Careers/jobs -> HTTP 429
- `https://pwc.wd3.myworkdayjobs.com/Global_Campus_Careers` → HTTP **429** | 28303 bytes | text/html; charset=UTF-8 | título: __
  - plataforma detectada: **Workday**
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)
  - Workday JSON: https://pwc.wd3.myworkdayjobs.com/wday/cxs/pwc/Global_Campus_Careers/jobs -> HTTP 429

## EY
- `https://careers.ey.com/ey/search/?locationsearch=Barcelona` → HTTP **200** | 203125 bytes | text/html;charset=UTF-8 | título: _Barcelona - EY Jobs_
  - plataforma detectada: **SuccessFactors**
  - palabras clave en la página: {'barcelona': 158, 'práctica': 10, 'network': 1}
- `https://www.ey.com/es_es/careers` → HTTP **200** | 212864 bytes | text/html;charset=utf-8 | título: _EY Careers | EY - España_
  - palabras clave en la página: {'ciberseguridad': 2, 'cybersecurity': 2}

## KPMG
- `https://kpmg.com/es/es/home/carreras.html` → HTTP **200** | 196956 bytes | text/html;charset=utf-8 | título: _Carreras_
  - redirige a: `https://kpmg.com/es/es/carreras.html`
  - palabras clave en la página: {'intern': 5, 'trainee': 5, 'ciberseguridad': 6}
- `https://kpmg.com/es/es/carreras.html` → HTTP **200** | 196956 bytes | text/html;charset=utf-8 | título: _Carreras_
  - palabras clave en la página: {'intern': 5, 'trainee': 5, 'ciberseguridad': 6}

## Accenture
- `https://www.accenture.com/es-es/careers/jobsearch?jk=pr%C3%A1cticas&sb=1&vw=0&is_rj=0&pg=1` → HTTP **200** | 155591 bytes | text/html;charset=utf-8 | título: _Search Jobs | Accenture_
  - plataforma detectada: **Workday**
  - palabras clave en la página: {'ciberseguridad': 3, 'cybersecurity': 2, 'redes': 7}
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)
  - Workday JSON: https://accenture.wd103.myworkdayjobs.com/wday/cxs/accenture/AccentureCareers/jobs -> HTTP 429
- `https://www.accenture.com/es-es/careers` → HTTP **200** | 183856 bytes | text/html;charset=utf-8 | título: _Oportunidades de carrera en Accenture_
  - plataforma detectada: **Workday**
  - palabras clave en la página: {'práctica': 1, 'intern': 1, 'ciberseguridad': 3, 'cybersecurity': 2, 'redes': 7}
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)
  - Workday JSON: https://accenture.wd103.myworkdayjobs.com/wday/cxs/accenture/AccentureCareers/jobs -> HTTP 429

## Sii
- `https://sii-group.com/es-ES/careers` → HTTP **404** | 92266 bytes | text/html; charset=utf-8 | título: _Page not found | SII Group Spain_
  - palabras clave en la página: {'barcelona': 2, 'intern': 1, 'ciberseguridad': 4}
- `https://www.sii-group.com/es-ES` → HTTP **404** | 1662 bytes | text/html | título: _404 Not Found_

## NTT DATA
- `https://careers.emeal.nttdata.com/` → HTTP **200** | 484020 bytes | text/html;charset=UTF-8 | título: _Jobs NTT DATA EMEAL_
  - redirige a: `https://careers.emeal.nttdata.com/s/?language=es`
  - plataforma detectada: **SuccessFactors**
  - palabras clave en la página: {'intern': 22, 'redes': 3, 'network': 12}
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)
- `https://es.nttdata.com/careers` → HTTP **200** | 109738 bytes | text/html; charset=utf-8 | título: _Transformamos compañías, anticipándonos al futuro | NTT DATA_
  - redirige a: `https://es.nttdata.com/`
  - palabras clave en la página: {'ciberseguridad': 7, 'cybersecurity': 3, 'network': 3}
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)

## Capgemini
- `https://www.capgemini.com/es-es/carreras/encuentra-tu-oferta/` → HTTP **404** | 213555 bytes | text/html; charset=utf-8 | título: _Page not found - Capgemini Spain_
  - palabras clave en la página: {'intern': 1, 'ciberseguridad': 7, 'redes': 7}
- `https://www.capgemini.com/es-es/carreras/` → HTTP **404** | 213515 bytes | text/html; charset=utf-8 | título: _Page not found - Capgemini Spain_
  - palabras clave en la página: {'intern': 1, 'ciberseguridad': 7, 'redes': 7}

## Minsait
- `https://careers.indracompany.com/` → **ERROR** ConnectionError: HTTPSConnectionPool(host='careers.indracompany.com', port=443): Max retries exceeded with url: / (Caused by NameResoluti
- `https://www.minsait.com/es/talento` → HTTP **200** | 491122 bytes | text/html; charset=utf-8 | título: _Talento | Minsait_
  - palabras clave en la página: {'intern': 2, 'cybersecurity': 9, 'redes': 2, 'network': 11}

## UPC FIB
- `https://borsapractiques.fib.upc.edu/en/ofertes_ltd` → HTTP **200** | 67711 bytes | text/html; charset=UTF-8 | título: _Job site | Facultat d'Informàtica de Barcelona_
  - palabras clave en la página: {'barcelona': 12, 'práctica': 2, 'intern': 1, 'trainee': 1, 'cybersecurity': 1, 'network': 1}
  - ⚠️ posible bloqueo anti-bots (captcha/cloudflare)

## UPC ETSETB
- `https://telecos.upc.edu/ca/empreses` → HTTP **200** | 58493 bytes | text/html;charset=utf-8 | título: _Empreses i Recerca — Escola Tècnica Superior d'Enginyeria de Telecomun_
  - redirige a: `https://telecos.upc.edu/ca/empreses-i-recerca`
  - palabras clave en la página: {'barcelona': 10}
- `https://telecos.upc.edu/ca/estudiants/practiques-en-empreses` → HTTP **404** | 26 bytes | application/json | título: __
