import html
import json
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

MUNICIPIOS_HIDALGO = [
    "Acatlán", "Acaxochitlán", "Actopan", "Agua Blanca de Iturbide", "Ajacuba",
    "Alfajayucan", "Almoloya", "Apan", "Atitalaquia", "Atlapexco",
    "Atotonilco de Tula", "Atotonilco el Grande", "Calnali", "Cardonal", "Chapantongo",
    "Chapulhuacán", "Chilcuautla", "Cuautepec de Hinojosa", "El Arenal", "Eloxochitlán",
    "Emiliano Zapata", "Epazoyucan", "Francisco I. Madero", "Huasca de Ocampo", "Huautla",
    "Huazalingo", "Huehuetla", "Huejutla de Reyes", "Huitzilan de Serdán", "Ixmiquilpan",
    "Jacala de Ledezma", "Jaltocán", "Juárez Hidalgo", "La Misión", "Lolotla",
    "Metepec", "Metztitlán", "Mineral del Chico", "Mineral del Monte", "Mixquiahuala de Juárez",
    "Molango de Escamilla", "Nicolás Flores", "Nopala de Villagrán", "Omitlán de Juárez", "Pachuca de Soto",
    "Pacula", "Pisaflores", "Progreso de Obregón", "San Agustín Metzquititlán", "San Agustín Tlaxiaca",
    "San Bartolo Tutotepec", "San Felipe Orizatlán", "San Salvador", "Santiago de Anaya", "Santiago Tulantepec de Lugo Guerrero",
    "Singuilucan", "Tasquillo", "Tecozautla", "Tenango de Doria", "Tepeapulco",
    "Tepehuacán de Guerrero", "Tepeji del Río de Ocampo", "Tepetitlán", "Tetepango", "Tezontepec de Aldama",
    "Tianguistengo", "Tizayuca", "Tlahuelilpan", "Tlahuiltepa", "Tlanchinol",
    "Tlaxcoapan", "Tolcayuca", "Tula de Allende", "Tulancingo de Bravo", "Xochiatipan",
    "Xochicoatlán", "Yahualica", "Zacualtipán de Ángeles", "Zapotlán de Juárez", "Zempoala",
    "Zimapán"
]

ALIAS_MUNICIPIOS = {
    "huejutla": "Huejutla de Reyes",
    "tepehuacan": "Tepehuacán de Guerrero",
    "molango": "Molango de Escamilla",
    "pachuca": "Pachuca de Soto",
    "tulancingo": "Tulancingo de Bravo",
    "tula": "Tula de Allende",
    "mineral de la reforma": "Pachuca de Soto",
    "real del monte": "Mineral del Monte",
    "zacualtipan": "Zacualtipán de Ángeles",
    "ixmiquilpan": "Ixmiquilpan",
    "metztitlan": "Metztitlán",
    "lolotla": "Lolotla",
    "xochicoatlan": "Xochicoatlán",
    "tlanchinol": "Tlanchinol",
    "calnali": "Calnali",
    "huazalingo": "Huazalingo",
    "yahualica": "Yahualica",
    "atlapexco": "Atlapexco",
    "jaltocan": "Jaltocán",
    "xochiatipan": "Xochiatipan",
    "orizatlan": "San Felipe Orizatlán",
    "tenango": "Tenango de Doria",
    "huehuetla": "Huehuetla",
    "san bartolo": "San Bartolo Tutotepec",
    "agua blanca": "Agua Blanca de Iturbide",
    "huasca": "Huasca de Ocampo",
    "acaxochitlan": "Acaxochitlán",
    "cuautepec": "Cuautepec de Hinojosa",
    "cardonal": "Cardonal",
    "chapulhuacan": "Chapulhuacán",
    "jacala": "Jacala de Ledezma",
    "zimapan": "Zimapán",
    "tasquillo": "Tasquillo",
    "tecozautla": "Tecozautla",
    "nopala": "Nopala de Villagrán",
    "tepeji": "Tepeji del Río de Ocampo",
}


def normalizar(texto: str) -> str:
    decodificado = html.unescape(str(texto or ""))
    s = unicodedata.normalize("NFD", decodificado)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-zA-Z0-9\s]", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def recoletar_texto_notas() -> str:
    partes = []
    carpeta_notas = RAIZ / "notas"
    if carpeta_notas.exists():
        for html_file in sorted(carpeta_notas.glob("*.html")):
            if html_file.name.lower() in {"menu.html", "maps.html"}:
                continue
            raw_html = html_file.read_text(encoding="utf-8", errors="ignore")
            # Quitar scripts y estilos antes de limpiar etiquetas
            sin_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.S | re.I)
            txt = re.sub(r"<[^>]+>", " ", sin_script)
            partes.append(html.unescape(txt))

    for archivo_extra in ["rss.xml", "index.html"]:
        p = RAIZ / archivo_extra
        if p.exists():
            raw = p.read_text(encoding="utf-8", errors="ignore")
            sin_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
            partes.append(html.unescape(re.sub(r"<[^>]+>", " ", sin_script)))

    return " " + normalizar(" ".join(partes)) + " "


def contar_menciones(texto_norm: str) -> dict[str, int]:
    conteos = {normalizar(m): 0 for m in MUNICIPIOS_HIDALGO}

    for m in MUNICIPIOS_HIDALGO:
        clave = normalizar(m)
        if not clave:
            continue
        patron = re.compile(rf"(?:^|\s){re.escape(clave)}(?=\s|$)")
        conteos[clave] += len(patron.findall(texto_norm))

    for alias, oficial in ALIAS_MUNICIPIOS.items():
        alias_norm = normalizar(alias)
        oficial_norm = normalizar(oficial)
        if oficial_norm not in conteos:
            continue
        patron = re.compile(rf"(?:^|\s){re.escape(alias_norm)}(?=\s|$)")
        hallados = len(patron.findall(texto_norm))
        if hallados:
            extra = max(0, hallados - conteos[oficial_norm]) if alias_norm in oficial_norm and alias_norm != oficial_norm else hallados
            conteos[oficial_norm] += extra

    return conteos


def redondear_coords(coords, decimales=4):
    if isinstance(coords, (int, float)):
        return round(coords, decimales)
    if isinstance(coords, list):
        return [redondear_coords(c, decimales) for c in coords]
    return coords


def buscar_geojson() -> Path:
    candidatos = [
        RAIZ / "inventario" / "mapas" / "13_Hidalgo.json",
        RAIZ / "inventario" / "mapas" / "MX-HID.json",
        RAIZ / "inventario" / "mapas" / "MX-HID_2.json",
        RAIZ / "MX-HID_2.json",
        RAIZ / "mx-hid_2.json",
        RAIZ / "MX-HID.json",
        RAIZ / "13_Hidalgo.json",
    ]
    for p in candidatos:
        if p.exists():
            return p
    raise FileNotFoundError("No se encontró GeoJSON de Hidalgo.")


def extraer_features(data) -> list[dict]:
    if isinstance(data, dict) and isinstance(data.get("features"), list):
        return data["features"]
    if isinstance(data, list):
        return data
    return []


def main():
    ruta_geo = buscar_geojson()
    raw_data = json.loads(ruta_geo.read_text(encoding="utf-8"))
    features = extraer_features(raw_data)

    texto_norm = recoletar_texto_notas()
    conteos = contar_menciones(texto_norm)

    features_salida = []
    for feat in features:
        props = dict(feat.get("properties") or {})
        nombre_raw = (
            props.get("NOMGEO") or props.get("nomgeo") or props.get("NOMBRE")
            or props.get("nombre") or props.get("NAME") or props.get("name")
            or props.get("NOM_MUN") or props.get("nom_mun") or props.get("MUNICIPIO")
            or props.get("municipio") or "Municipio"
        )
        clave_norm = normalizar(nombre_raw)
        menciones = conteos.get(clave_norm, 0)

        if menciones == 0:
            for alias, oficial in ALIAS_MUNICIPIOS.items():
                if normalizar(alias) == clave_norm or normalizar(oficial) == clave_norm:
                    menciones = conteos.get(normalizar(oficial), 0)
                    break

        props["MENCIONES_NOTAS"] = menciones
        geom = dict(feat.get("geometry") or {})
        if "coordinates" in geom:
            geom["coordinates"] = redondear_coords(geom["coordinates"], decimales=4)

        features_salida.append({
            "type": "Feature",
            "properties": props,
            "geometry": geom
        })

    salida = {
        "type": "FeatureCollection",
        "features": features_salida
    }

    destino = RAIZ / "mapa-hidalgo-listo.json"
    destino.write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    top = sorted(conteos.items(), key=lambda x: x[1], reverse=True)[:10]
    print(f"Fuente: {ruta_geo.name} -> Generado: {destino} ({destino.stat().st_size / 1024:.1f} KB)")
    print("Top menciones:", [(k, v) for k, v in top if v > 0])


if __name__ == "__main__":
    main()
