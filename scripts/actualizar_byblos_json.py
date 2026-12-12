import json
from pathlib import Path
import re
import unicodedata

# Raíz del repositorio (asumiendo que el script vive en ./scripts/)
RAIZ = Path(__file__).resolve().parent.parent

RUTAS_ENTRADA_CANDIDATAS = [
    RAIZ / "byblos-acervo.json",
    RAIZ / "data" / "byblos-acervo.json",
    RAIZ / "biblioteca-acervo.json",
]

CARPETAS_ESCANEADAS = [
    RAIZ / "inventario" / "curaduria",
    RAIZ / "inventario" / "fichas",
    RAIZ / "inventario" / "logos",
    RAIZ / "inventario" / "perfiles",
    RAIZ / "inventario" / "nahuatl",
    RAIZ / "inventario" / "graficos",
    RAIZ / "inventario" / "proyectos",
    RAIZ / "inventario" / "PDF_consult",
    RAIZ / "inventario" / "otros",
]

EXTENSIONES_SOPORTADAS = {".png", ".jpg", ".jpeg", ".webp", ".pdf"}


def normalizar_clave(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto or "")
    sin_acentos = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", sin_acentos.lower()).strip("-")


def cargar_entradas_existentes() -> list[dict]:
    for ruta in RUTAS_ENTRADA_CANDIDATAS:
        if ruta.exists() and ruta.is_file():
            try:
                data = json.loads(ruta.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    return data
            except Exception as exc:
                print(f"[AVISO] No se pudo leer {ruta}: {exc}")
    return []


def construir_indice_existente(entradas: list[dict]) -> tuple[set[str], set[str]]:
    rutas_conocidas = set()
    ids_conocidos = set()
    for item in entradas:
        if not isinstance(item, dict):
            continue
        for campo in ("ruta_github", "ruta_ficha_pdf", "miniatura"):
            val = item.get(campo)
            if isinstance(val, str) and val.strip():
                rutas_conocidas.add(val.strip().lstrip("./").lower())
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id.strip():
            ids_conocidos.add(item_id.strip().lower())
    return rutas_conocidas, ids_conocidos


def crear_pieza_base(archivo: Path, idx_nuevo: int) -> dict:
    rel_posix = archivo.relative_to(RAIZ).as_posix()
    ruta_rel_web = f"./{rel_posix}"
    ext = archivo.suffix.lower()
    es_pdf = ext == ".pdf"

    miniatura_candidata = RAIZ / "inventario" / "miniaturas" / f"{archivo.stem}-thumb.jpg"
    if miniatura_candidata.exists():
        miniatura_web = f"./{miniatura_candidata.relative_to(RAIZ).as_posix()}"
    elif not es_pdf:
        miniatura_web = ruta_rel_web
    else:
        miniatura_web = "./inventario/logos/logo_colazc.png"

    base_id = normalizar_clave(archivo.stem) or f"pieza-{idx_nuevo:03d}"

    return {
        "id": base_id,
        "clave_matriz": "AZC-YOL-v2 / BH-XXX / OBJ-XXX / PZA-XXX",
        "titulo": archivo.stem.replace("_", " ").replace("-", " ").title(),
        "categoria": "Documento / Ficha PDF" if es_pdf else "Fotografía / Evidencia Visual",
        "soporte": ext.lstrip(".").upper(),
        "ruta_github": "" if es_pdf else ruta_rel_web,
        "ruta_ficha_pdf": ruta_rel_web if es_pdf else "",
        "miniatura": miniatura_web,
        "logo_institucional": "./inventario/logos/logo_colazc.png",
        "fecha_emision": "Por verificar",
        "fecha_incorporacion": "12 / 12 / 2026",
        "expediente_folio": "Por verificar",
        "jurisdiccion": "Sierra Alta de Hidalgo",
        "instancia_emisora": "Colectivo Azcapaltin",
        "autoria_doctrinal": "Colectivo Azcapaltin / Lugar de Hormigas · Línea conceptual y autoría de Mauro Brian Ulisses Corona Márquez",
        "resumen_vitrina": f"Pieza incorporada al acervo de Byblos ({archivo.name}) pendiente de curaduría detallada.",
        "contexto": (
            f"Registro generado automáticamente para el archivo {rel_posix} dentro del repositorio "
            "colectivoazcapaltin/expediente-sierra-alta. Completar cédula curatorial y verificar "
            "blindaje de datos personales conforme al Reglamento 04 antes de su difusión pública."
        ),
        "etiquetas": ["Colectivo Azcapaltin", "Proyecto Yolitli", "Sierra Alta Hidalgo"],
        "estatus": "Pendiente de revisión curatorial",
        "licencia": "CC BY-NC-SA 4.0 (LFDA / INDAUTOR)",
    }


def actualizar_byblos_json() -> Path:
    entradas = cargar_entradas_existentes()
    rutas_conocidas, ids_conocidos = construir_indice_existente(entradas)

    agregadas = 0
    for carpeta in CARPETAS_ESCANEADAS:
        if not carpeta.exists() or not carpeta.is_dir():
            continue
        for archivo in sorted(carpeta.rglob("*"), key=lambda p: p.as_posix().lower()):
            if not archivo.is_file():
                continue
            if archivo.suffix.lower() not in EXTENSIONES_SOPORTADAS:
                continue

            rel_posix = archivo.relative_to(RAIZ).as_posix().lower()
            if rel_posix in rutas_conocidas:
                continue

            agregadas += 1
            nueva_pieza = crear_pieza_base(archivo, agregadas)
            while nueva_pieza["id"].lower() in ids_conocidos:
                nueva_pieza["id"] = f"{nueva_pieza['id']}-{agregadas}"

            entradas.append(nueva_pieza)
            rutas_conocidas.add(rel_posix)
            ids_conocidos.add(nueva_pieza["id"].lower())

    salida = RAIZ / "byblos-acervo.json"
    salida.write_text(
        json.dumps(entradas, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Archivo {salida} actualizado. Nuevas piezas agregadas: {agregadas}. Total: {len(entradas)}")
    return salida


if __name__ == "__main__":
    actualizar_byblos_json()
