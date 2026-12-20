#!/usr/bin/env python3
"""Convierte las capturas de la app en imágenes WebP para la web (src/img/).

Las capturas se generan en el repositorio de la app, una vez por idioma:

    for l in es ca en; do
      V2M_LANG=$l flutter test --update-goldens tool/capturas/pantallas_test.dart
    done

Uso: python3 capturas.py [ruta del repositorio de la app]
     (por defecto ../Voice2MailApp)
"""

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
APP = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "Voice2MailApp"
SRC = APP / "tool/capturas/out"
OUT = ROOT / "src/img"

# nombre en la web: (captura de la app, alto del recorte en px de la captura o None)
SHOTS = {
    "inicio": ("1_principal", None),
    "oscuro": ("1b_principal_oscuro", None),
    "grabando": ("2b_grabando_bloqueado", 1468),
    "asistente": ("7_asistente_1", 1468),
    "correo": ("5_cuenta_correo", 1468),
    "transcripcion": ("6_transcripcion", None),
    "movil": ("6b_transcripcion_movil", None),
    "openrouter": ("6c_transcripcion_openrouter", None),
    "nota": ("3_nota_error", 1468),
    "seleccion": ("3c_seleccion", None),
    "configuracion": ("4_configuracion", None),
}
WIDTH = 540  # la mitad de la captura: nítida en pantallas de alta densidad


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in ["es", "ca", "en"]:
        for name, (shot, crop) in SHOTS.items():
            im = Image.open(SRC / lang / f"{shot}.png").convert("RGB")
            if crop:
                im = im.crop((0, 0, im.width, crop))
            im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
            target = OUT / f"pantalla_{name}_{lang}.webp"
            im.save(target, "WEBP", quality=82, method=6)
            print(f"{target.name}: {im.width}×{im.height}, {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
