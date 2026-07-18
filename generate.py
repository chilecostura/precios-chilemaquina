# -*- coding: utf-8 -*-
"""
Generador del buscador de precios de ChileMaquina.
Descarga el catálogo completo desde la API de Jumpseller y genera site/index.html
a partir de template.html. Pensado para ejecutarse en GitHub Actions (cron diario).

Credenciales (variables de entorno):
  JUMPSELLER_LOGIN      -> API Login (panel Jumpseller > cuenta admin)
  JUMPSELLER_AUTHTOKEN  -> Auth Token (mismo lugar)

Documentación API: https://jumpseller.com/support/api/
  Base: https://api.jumpseller.com/v1/  |  máx 100 por página  |  240 req/min
"""
import json
import os
import sys
import time
import datetime
import zoneinfo

import requests

API = "https://api.jumpseller.com/v1/products.json"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def fetch_all_products(login, authtoken):
    """Descarga todas las páginas del catálogo (100 por página)."""
    products = []
    page = 1
    while True:
        r = requests.get(
            API,
            params={"login": login, "authtoken": authtoken, "page": page, "limit": 100},
            timeout=60,
        )
        r.raise_for_status()
        batch = r.json()
        if not batch:
            break
        products.extend(x["product"] for x in batch)
        page += 1
        time.sleep(0.3)  # margen amplio bajo el límite de 8 req/s
        if page > 100:  # tope de seguridad: 10.000 productos
            break
    return products


def compact(products):
    """Reduce cada producto a los campos que usa el buscador. Solo disponibles."""
    out = []
    for p in products:
        if p.get("status") != "available":
            continue
        cats = [c.get("name", "") for c in (p.get("categories") or [])][:3]
        variants = []
        for v in (p.get("variants") or []):
            vname = " / ".join(
                str(o.get("value", "")) for o in (v.get("options") or [])
            ) or (v.get("sku") or "")
            variants.append({
                "n": vname[:60],
                "p": v.get("price"),
                "s": v.get("stock"),
                "su": bool(v.get("stock_unlimited")),
                "k": v.get("sku") or "",
            })
        out.append({
            "n": (p.get("name") or "").strip(),
            "k": (p.get("sku") or "").strip(),
            "b": (p.get("brand") or "").strip(),
            "p": p.get("price"),
            "cp": p.get("compare_at_price"),
            "d": p.get("discount"),
            "s": p.get("stock"),
            "su": bool(p.get("stock_unlimited")),
            "st": p.get("status"),
            "c": cats,
            "u": p.get("permalink") or "",
            "v": variants,
        })
    return out


def build_html(compact_products):
    """Inserta datos y fecha en la plantilla y devuelve el HTML final."""
    tpl = open(os.path.join(BASE_DIR, "template.html"), encoding="utf-8").read()
    data = json.dumps(compact_products, ensure_ascii=False, separators=(",", ":"))
    fecha = datetime.datetime.now(
        zoneinfo.ZoneInfo("America/Santiago")
    ).strftime("%d-%m-%Y")
    return tpl.replace("__DATA__", data).replace("__FECHA__", fecha)


def main():
    # .strip() elimina espacios y saltos de línea que pueden colarse al pegar
    login = (os.environ.get("JUMPSELLER_LOGIN") or "").strip()
    authtoken = (os.environ.get("JUMPSELLER_AUTHTOKEN") or "").strip()
    if not login or not authtoken:
        sys.exit("ERROR: faltan JUMPSELLER_LOGIN y/o JUMPSELLER_AUTHTOKEN")

    products = fetch_all_products(login, authtoken)
    if len(products) < 100:
        # Protección: si la API devuelve muy pocos productos, algo anda mal;
        # es preferible no publicar una página vacía encima de la existente.
        sys.exit(f"ERROR: solo se obtuvieron {len(products)} productos; se aborta.")

    comp = compact(products)
    html = build_html(comp)

    os.makedirs(os.path.join(BASE_DIR, "site"), exist_ok=True)
    with open(os.path.join(BASE_DIR, "site", "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print(f"OK: {len(comp)} productos disponibles publicados "
          f"(de {len(products)} totales en el catálogo).")


if __name__ == "__main__":
    main()
