#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob
import json
import os
import re
from datetime import datetime, timezone

BASE_URL = "https://colectivoazcapaltin.github.io/expediente-sierra-alta"
NOTAS_DIR = "notas"


def extraer_texto_limpio(html: str, patron: str, por_defecto: str = "") -> str:
    match = re.search(patron, html, re.IGNORECASE | re.DOTALL)
    if not match:
        return por_defecto
    texto = re.sub(r"<[^>]+>", " ", match.group(1))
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


def leer_notas():
    archivos = sorted(glob.glob(os.path.join(NOTAS_DIR, "*.html")))
    notas = []

    for idx, ruta in enumerate(archivos, start=1):
        with open(ruta, "r", encoding="utf-8") as f:
            html = f.read()

        nombre_archivo = os.path.basename(ruta).replace("\\", "/")
        url_relativa = f"{NOTAS_DIR}/{nombre_archivo}"
        url_completa = f"{BASE_URL}/{url_relativa}"

        titulo_completo = extraer_texto_limpio(html, r"<title>(.*?)</title>", f"Entrega {idx:02d}")
        titulo = titulo_completo.split("|")[0].strip()
        if ":" in titulo and titulo.lower().startswith("nota #"):
            titulo = titulo.split(":", 1)[1].strip()

        meta = extraer_texto_limpio(
            html,
            r'SERIE CRONOLÓGICA\s*•\s*([^<]+)',
            f"ENTREGA {idx:02d}",
        )
        resumen = extraer_texto_limpio(
            html,
            r'<p[^>]*class="[^"]*italic[^"]*"[^>]*>(.*?)</p>',
            "Crónica documental del Colectivo Azcapaltin.",
        )
        claves = extraer_texto_limpio(
            html,
            r"<aside[^>]*>.*?</ul>\s*</aside>",
            "Expediente Sierra Alta • Colectivo Azcapaltin",
        )
        if "Claves y Folios" in claves or "Expedientes y Referencias" in claves:
            claves = re.sub(r"^.*?(?:•\s*)", "", claves, count=1).strip()

        notas.append(
            {
                "meta": f"ENTREGA {idx:02d} • {meta}".upper(),
                "titulo": titulo,
                "resumen": resumen,
                "claves": claves[:220],
                "url": url_relativa,
                "url_completa": url_completa,
            }
        )

    return notas


def actualizar_index(notas):
    with open("index.html", "r", encoding="utf-8") as f:
        contenido = f.read()

    lista_js = []
    for n in notas:
        lista_js.append(
            "            {\n"
            f"                meta: {json.dumps(n['meta'], ensure_ascii=False)},\n"
            f"                titulo: {json.dumps(n['titulo'], ensure_ascii=False)},\n"
            f"                resumen: {json.dumps(n['resumen'], ensure_ascii=False)},\n"
            f"                claves: {json.dumps(n['claves'], ensure_ascii=False)},\n"
            f"                url: {json.dumps(n['url'], ensure_ascii=False)}\n"
            "            }"
        )

    nuevo_bloque = "        const notasEdicion = [\n" + ",\n".join(lista_js) + "\n        ];"
    nuevo_contenido, cambios = re.subn(
        r"        const notasEdicion = \[.*?\];",
        nuevo_bloque,
        contenido,
        flags=re.DOTALL,
    )

    if cambios == 0:
        raise RuntimeError("No se encontró 'const notasEdicion = [...]' en index.html")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(nuevo_contenido)


def actualizar_rss(notas):
    ahora_rfc2822 = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    items_xml = []

    for i, n in enumerate(notas):
        titulo_rss = escapar_xml(f"{n['meta'].split('•')[0].strip().title()}: {n['titulo']}")
        link_rss = escapar_xml(n["url_completa"])
        desc_rss = escapar_xml(n["resumen"])
        items_xml.append(
            "    <item>\n"
            f"      <title>{titulo_rss}</title>\n"
            f"      <link>{link_rss}</link>\n"
            f'      <guid isPermaLink="true">{link_rss}</guid>\n'
            f"      <pubDate>{ahora_rfc2822}</pubDate>\n"
            f"      <description>{desc_rss}</description>\n"
            "    </item>"
        )

    rss_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>El Expediente Sierra Alta — Colectivo Azcapaltin</title>\n"
        f"    <link>{BASE_URL}/</link>\n"
        "    <description>Crónica cívica, seguimiento documental y relatorías públicas de la Sierra Alta de Hidalgo.</description>\n"
        "    <language>es-mx</language>\n"
        f"    <lastBuildDate>{ahora_rfc2822}</lastBuildDate>\n"
        f'    <atom:link href="{BASE_URL}/rss.xml" rel="self" type="application/rss+xml" />\n\n'
        + "\n\n".join(items_xml)
        + ("\n\n" if items_xml else "\n")
        + "  </channel>\n"
        "</rss>\n"
    )

    with open("rss.xml", "w", encoding="utf-8") as f:
        f.write(rss_xml)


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

    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )

    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap_xml)


def main():
    notas = leer_notas()
    actualizar_index(notas)
    actualizar_rss(notas)
    actualizar_sitemap(notas)
    print(f"Portal actualizado con {len(notas)} nota(s).")


if __name__ == "__main__":
    main()
