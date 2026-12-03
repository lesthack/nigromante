# Lector de novela con Pelican

Proyecto independiente para publicar una novela por entregas como sitio estático. `base/` es únicamente una referencia visual y no es necesaria para generar el sitio.

## Requisitos e instalación

Se requiere Python 3.10 o posterior. Desde esta carpeta:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
```

## Desarrollo y publicación

```bash
make dev
```

Abre la dirección que muestra Pelican, normalmente <http://localhost:8000/>. La vista previa se genera en `output-dev/`, separada de la salida de publicación. Para generar el sitio:

```bash
make build
```

El resultado queda en `output/`. Es una carpeta generada: **no guardes archivos originales allí**. La generación no elimina automáticamente archivos de compilaciones anteriores; si cambias o eliminas un capítulo, revisa y retira de `output/` sus páginas antiguas antes de publicar.

Para publicar bajo un dominio o subdirectorio, configura la URL pública sin barra final:

```bash
SITEURL=https://ejemplo.com/novela make build
```

Sin `SITEURL`, las rutas parten de la raíz del dominio, apropiado para la vista local y sitios publicados en `/`. Sirve `output/` mediante HTTP; abrir directamente los archivos con `file://` no está soportado.

### GitHub Pages

El workflow `.github/workflows/pages.yml`, situado en la raíz del repositorio, comprueba y publica el sitio automáticamente al subir cambios a `main`. También se puede ejecutar manualmente desde la pestaña **Actions**.

Para activarlo, en el repositorio de GitHub abre **Settings → Pages → Build and deployment** y selecciona **GitHub Actions** como fuente. El workflow obtiene la URL pública de Pages, incluido el subdirectorio del repositorio, y genera el sitio en un entorno limpio. Para `lesthack/nigromante`, la dirección prevista es <https://lesthack.github.io/nigromante/>.

La disponibilidad de Pages depende de la visibilidad del repositorio y del plan de GitHub. No se publican `output-dev/` ni los borradores.

## Editar la novela

En `pelicanconf.py` puedes cambiar `SITENAME`, `AUTHOR`, `NOVEL_SUBTITLE`, `NOVEL_SYNOPSIS`, `NOVEL_COVER` y `NOVEL_COVER_ALT`. Las imágenes propias van en `content/images/`; usa rutas como `images/portada.jpg` en los metadatos.

Los dos capítulos incluidos son **fragmentos de ejemplo**, no una migración completa de la novela de `base/`. Sustitúyelos o amplíalos con tu propio contenido.

## Añadir un capítulo

Crea un archivo `.md` en `content/chapters/`:

```markdown
Title: Un nuevo capítulo
Date: 2026-11-01
Slug: un-nuevo-capitulo
Orden: 3
Volumen: Vol. 01
Subtitulo: Un subtítulo opcional
Banner: images/banner.jpg
Status: draft

Aquí empieza el capítulo.
```

- `Title`, `Date`, `Slug` y `Orden` identifican el capítulo. Usa un slug único, estable y apto para URL.
- `Orden` debe ser un entero positivo único entre capítulos publicados; el índice y los enlaces se ordenan por este campo, no por fecha. Pueden existir saltos.
- `Status: draft` mantiene el capítulo fuera del índice y de los enlaces entre capítulos. `make dev` genera una vista previa en `output-dev/borradores/`; `make build` no genera borradores. No publiques `output-dev/`.
- Cambia `Status` a `published` cuando quieras incluirlo en la novela.
- `Volumen`, `Subtitulo` y `Banner` son opcionales. El banner es decorativo.
- Para insertar una imagen desde el Markdown, utiliza por ejemplo `![Descripción]({static}/images/figura.jpg)`.

La primera versión admite Markdown estándar. Las directivas `:::transmision`, `:::acotacion` y `:::nota` de `base/` todavía no están implementadas.

## Pruebas

```bash
make test
```
