#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob
import json
import os
import re
from datetime import datetime, timezone

BASE_URL = "https://colectivoazcapaltin.github.io/expediente-sierra-alta"
NOTAS_DIR = "notas"


def limpiar_html(fragmento: str) -> str:
    texto = re.sub(r"<[^>]+>", " ", fragmento)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def escapar_xml(texto: str) -> str:
    return (
        texto.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def extraer_campo(html: str, patron: str, por_defecto: str) -> str:
    m = re.search(patron, html, re.IGNORECASE | re.DOTALL)
    if not m:
        return por_defecto
    limpio = limpiar_html(m.group(1))
    return limpio if limpio else por_defecto


def leer_notas():
    archivos = sorted(glob.glob(os.path.join(NOTAS_DIR, "*.html")))
    notas = []

    for idx, ruta in enumerate(archivos, start=1):
        with open(ruta, "r", encoding="utf-8") as f:
            html = f.read()

        nombre = os.path.basename(ruta).replace("\\", "/")
        url_rel = f"{NOTAS_DIR}/{nombre}"
        url_abs = f"{BASE_URL}/{url_rel}"

        titulo_raw = extraer_campo(html, r"<title>(.*?)</title>", f"Entrega {idx:02d}")
        titulo = titulo_raw.split("|")[0].strip()
        if ":" in titulo and titulo.lower().startswith("nota #"):
            titulo = titulo.split(":", 1)[1].strip()

        periodo = extraer_campo(
            html,
            r"SERIE CRONOLÓGICA\s*•\s*ENTREGA\s*\d+/\d+.*?([A-ZÁÉÍÓÚÑa-záéíóúñ\s–\-]+\d{4})",
            f"ENTREGA {idx:02d}",
        )

        resumen = extraer_campo(
            html,
            r'<p[^>]*class="[^"]*italic[^"]*"[^>]*>(.*?)</p>',
            "Crónica documental verificada del Colectivo Azcapaltin.",
        )

        claves_raw = extraer_campo(
            html,
            r"<aside[^>]*>(.*?)</aside>",
            "Expediente Sierra Alta • Colectivo Azcapaltin",
        )
        claves = re.sub(r"^.*?(?:•\s*)", "", claves_raw, count=1).strip()

        notas.append(
            {
                "meta": f"ENTREGA {idx:02d} • {periodo}".upper(),
                "titulo": titulo,
                "resumen": resumen,
                "claves": claves[:220],
                "url": url_rel,
                "url_completa": url_abs,
            }
        )

    return notas


def actualizar_index(notas):
    with open("index.html", "r", encoding="utf-8") as f:
        contenido = f.read()

    objetos = []
    for n in notas:
        objetos.append(
            "            {\n"
            f"                meta: {json.dumps(n['meta'], ensure_ascii=False)},\n"
            f"                titulo: {json.dumps(n['titulo'], ensure_ascii=False)},\n"
            f"                resumen: {json.dumps(n['resumen'], ensure_ascii=False)},\n"
            f"                claves: {json.dumps(n['claves'], ensure_ascii=False)},\n"
            f"                url: {json.dumps(n['url'], ensure_ascii=False)}\n"
            "            }"
        )

    nuevo_arreglo = "const notasEdicion = [\n" + ",\n".join(objetos) + "\n        ];"
    patron = re.compile(r"const notasEdicion\s*=\s*\[.*?\];", re.DOTALL)

    if not patron.search(contenido):
        raise RuntimeError("No se encontró 'const notasEdicion = [...]' en index.html")

    actualizado = patron.sub(lambda _: nuevo_arreglo, contenido, count=1)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(actualizado)


def actualizar_rss(notas):
    ahora = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    items = []

    for n in notas:
        titulo_rss = escapar_xml(f"{n['meta'].split('•')[0].strip().title()}: {n['titulo']}")
        link_rss = escapar_xml(n["url_completa"])
        desc_rss = escapar_xml(n["resumen"])
        items.append(
            "    <item>\n"
            f"      <title>{titulo_rss}</title>\n"
            f"      <link>{link_rss}</link>\n"
            f'      <guid isPermaLink="true">{link_rss}</guid>\n'
            f"      <pubDate>{ahora}</pubDate>\n"
            f"      <description>{desc_rss}</description>\n"
            "    </item>"
        )

    xml_rss = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>El Expediente Sierra Alta — Colectivo Azcapaltin</title>\n"
        f"    <link>{BASE_URL}/</link>\n"
        "    <description>Crónica cívica, seguimiento documental y relatorías públicas de la Sierra Alta de Hidalgo.</description>\n"
        "    <language>es-mx</language>\n"
        f"    <lastBuildDate>{ahora}</lastBuildDate>\n"
        f'    <atom:link href="{BASE_URL}/rss.xml" rel="self" type="application/rss+xml" />\n\n'
        + "\n\n".join(items)
        + ("\n\n" if items else "\n")
        + "  </channel>\n"
        "</rss>\n"
    )

    with open("rss.xml", "w", encoding="utf-8") as f:
        f.write(xml_rss)


def actualizar_sitemap(notas):
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [
        "  <url>\n"
        f"    <loc>{BASE_URL}/</loc>\n"
        f"    <lastmod>{hoy}</lastmod>\n"
        "    <changefreq>daily</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>"
    ]

    for n in notas:
        urls.append(
            "  <url>\n"
            f"    <loc>{escapar_xml(n['url_completa'])}</loc>\n"
            f"    <lastmod>{hoy}</lastmod>\n"
            "    <changefreq>weekly</changefreq>\n"
            "    <priority>0.8</priority>\n"
            "  </url>"
        )

    xml_sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )

    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(xml_sitemap)


def main():
    notas = leer_notas()
    actualizar_index(notas)
    actualizar_rss(notas)
    actualizar_sitemap(notas)
    print(f"OK: {len(notas)} notas procesadas.")


if __name__ == "__main__":
    main()
