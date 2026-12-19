# Web de Voice2Mail

Web estática de [Voice2Mail](https://voice2mail.martinezpenya.es) en castellano, valenciano e inglés,
servida por GitHub Pages desde la carpeta `docs/`. Aquí también se publican los APK (Releases) y
`version.json`, que la app consulta para avisar de versiones nuevas.

## Estructura

- `build.py`: textos de los tres idiomas y plantillas. Genera todo `docs/`
  (portada, guía de uso y política de privacidad).
- `capturas.py`: convierte las capturas de la app en `src/img/pantalla_*.webp`.
- `src/style.css`, `src/img/`, `src/fonts/`: recursos que se copian a `docs/assets/`.
  Las fuentes (Figtree y Fraunces, licencia OFL) se sirven desde la propia web.
- `docs/`: resultado generado. No se edita a mano.

## Generar

```bash
# 1. Capturas, en el repo de la app (una vez por idioma)
for l in es ca en; do
  V2M_LANG=$l flutter test --update-goldens tool/capturas/pantallas_test.dart
done
# 2. Aquí
python3 capturas.py      # lee ../Voice2MailApp/tool/capturas/out/
python3 build.py
```

Para verla: `cd docs && python3 -m http.server 8080`.

## Publicar una versión nueva de la app

1. En el repo de la app: subir `version` en `pubspec.yaml` y compilar la variante web:
   `flutter build apk --release --flavor web --target-platform android-arm,android-arm64
   --obfuscate --split-debug-info=build/symbols/<versión>`
2. Crear la release `v<versión>` en este repo con el archivo `voice2mail.apk`
   (`app-web-release.apk` renombrado) y su `.sha256`.
3. Actualizar `RELEASE` en `build.py` (versión, build, sha256, tamaño y novedades), ejecutar
   `python3 build.py` y subir. La app avisa a partir de ese momento (lo comprueba cada 12 horas).

Primero la release y después la web: así `version.json` nunca apunta a un archivo que no existe.

## Antes de publicar

- [x] DNS: `CNAME voice2mail → martinezpenya.github.io`
- [x] GitHub: Pages desde `main` / `docs`, dominio `voice2mail.martinezpenya.es`, Enforce HTTPS
- [x] Primera release con `voice2mail.apk` y `RELEASE` en `build.py`
- [ ] Alias de correo `contacto@martinezpenya.es` (el mismo que GiraColchón)
