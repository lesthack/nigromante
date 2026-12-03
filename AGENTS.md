# Guía del proyecto

- El sitio es un proyecto Pelican independiente en `src/`; ejecuta allí los comandos. `base/` es un prototipo ignorado por Git y solo una referencia visual, no una dependencia.
- Con Python 3.10+: `python3 -m venv .venv`, `source .venv/bin/activate` y `python -m pip install -e '.[test]'`. CI usa Python 3.12.
- Desde `src/`: `make dev` sirve y regenera la vista previa; `make test` ejecuta pytest; `make build` genera la versión de publicación. Prueba individual: `python -m pytest tests/test_site.py::test_site_order_navigation_drafts_and_subpath`.
- La configuración y los datos generales están en `src/pelicanconf.py`; los capítulos Markdown están en `src/content/chapters/` y el theme Jinja/CSS en `src/themes/novela/`. Las directivas `:::transmision`, `:::acotacion` y `:::nota` del prototipo no están implementadas.
- `src/plugins/chapters.py` valida `Orden` positivo y único y slugs únicos entre capítulos publicados, los ordena y prepara el índice y enlaces anterior/siguiente. Actualiza `src/tests/test_site.py` al cambiar estas reglas o la publicación de borradores.
- Conserva `DEFAULT_METADATA` con una categoría: Pelican 4.12 la necesita para generar borradores aun con las páginas de categorías desactivadas.
- `make dev` escribe `src/output-dev/` e incluye vistas previas de borradores; `make build` escribe `src/output/` sin generarlas. Ninguno limpia automáticamente la salida: una página antigua puede permanecer tras renombrar o eliminar contenido. No publiques `output-dev/`.
- `src/publishconf.py` toma `SITEURL` del entorno; configúralo con la URL pública, incluido el subdirectorio, al verificar una compilación de producción. `.github/workflows/pages.yml` ejecuta las pruebas y publica `src/output/` en GitHub Pages usando la URL de `configure-pages`.
