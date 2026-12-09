import json
from pathlib import Path

# Como el script vive en ./scripts/, subimos un nivel para llegar a la raíz del repo
RAIZ = Path(__file__).resolve().parent.parent

# Únicamente ocultamos estas carpetas; todas las demás se incorporan al menú
CARPETAS_OCULTAS = {".github", "inventario", "scripts"}

# Nombres legibles para las carpetas conocidas (y formateo automático para las nuevas)
ETIQUETAS_PERSONALIZADAS = {
    "history": "Historial",
    "legal-y-quejas": "Legal y Quejas",
    "notas": "Notas",
    "proyecto-yolotl": "Proyecto Yólotl",
    "proyecto-yolitli": "Proyecto Yólotl",
    "relatorias-publicas": "Relatorías Públicas",
}


def formatear_etiqueta(nombre_carpeta: str) -> str:
    clave = nombre_carpeta.lower()
    if clave in ETIQUETAS_PERSONALIZADAS:
        return ETIQUETAS_PERSONALIZADAS[clave]
    return nombre_carpeta.replace("-", " ").replace("_", " ").title()


def generar_json_rutas() -> Path:
    items = [
        {"label": "Inicio", "href": "./index.html", "activoEnInicio": True}
    ]

    carpetas = sorted(
        [
            p for p in RAIZ.iterdir()
            if p.is_dir()
            and not p.name.startswith(".")
            and p.name.lower() not in CARPETAS_OCULTAS
        ],
        key=lambda p: p.name.lower()
    )

    for carpeta in carpetas:
        items.append({
            "label": formatear_etiqueta(carpeta.name),
            "href": f"./{carpeta.name}/"
        })

    datos_menu = {
        "marca": "Colectivo Azcapaltin",
        "submarca": "Expediente Sierra Alta",
        "items": items
    }

    ruta_salida = RAIZ / "menu-rutas.json"
    ruta_salida.write_text(
        json.dumps(datos_menu, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    return ruta_salida


if __name__ == "__main__":
    salida = generar_json_rutas()
    print(f"JSON generado en: {salida}")
