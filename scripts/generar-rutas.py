import json
from pathlib import Path

RAIZ = Path(".")

# Carpetas excluidas del menú público
CARPETAS_OCULTAS = {".github", "inventario", "scripts"}

# Etiquetas legibles opcionales para carpetas conocidas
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

def construir_menu():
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

    salida = {
        "marca": "Colectivo Azcapaltin",
        "submarca": "Expediente Sierra Alta",
        "items": items
    }

    ruta_json = RAIZ / "menu-rutas.json"
    ruta_json.write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generado {ruta_json} con {len(items)} enlaces.")

if __name__ == "__main__":
    construir_menu()
  
