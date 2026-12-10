# Lector de novela y relatos con Pelican

Proyecto independiente para publicar una novela por entregas o una colección de relatos como sitio estático. Son dos modos de generación alternativos, no un único sitio combinado. `base/` es únicamente una referencia visual y no es necesaria para generar el sitio.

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

La disponibilidad de Pages depende de la visibilidad del repositorio y del plan de GitHub. El workflow actual publica **el modo relatos**; no se publican las vistas previas ni los borradores. Para publicar novela en GitHub Pages, cambia el workflow para ejecutar `make build` y subir `src/output/` en su lugar.

## Modo relatos

Guarda cada relato como un archivo Markdown en `content/relatos/`. El ejemplo `la-ultima-luz.md` se puede sustituir o eliminar. No hace falta añadir `Orden`: el catálogo muestra primero los relatos más recientes.

```markdown
Title: La última luz
Date: 2026-12-03
Slug: la-ultima-luz
Subtitulo: Un relato breve
Status: draft

Aquí comienza el relato.
```

`Title`, `Date` y `Slug` identifican el relato; usa un slug único y estable. `Subtitulo` y `Banner: images/banner.jpg` son opcionales. El borrador se puede previsualizar, pero queda fuera del catálogo y de la salida de publicación. Si el repositorio es público, los archivos Markdown subidos también lo serán, incluso los borradores.

### Audiorelatos

Guarda el archivo en `content/audio/` y añade su ruta a los metadatos del relato:

```markdown
Audio: audio/la-ultima-luz.mp3
```

La página mostrará controles nativos sin reproducción automática; si no hay `Audio`, no mostrará reproductor. No se restringe la extensión: el navegador debe ser compatible con el contenedor y el códec del archivo. MP3 es una opción ampliamente compatible; un MP4 solo reproducirá el sonido si su códec es compatible, no mostrará vídeo. Hay un enlace al archivo como alternativa. El texto del relato sigue disponible.

Pelican copia **todos** los archivos de `content/audio/` a la salida, incluso los que pertenezcan a borradores o no estén enlazados. No guardes ahí audio que deba permanecer privado. Revisa los límites de tamaño y uso de GitHub y GitHub Pages antes de añadir archivos grandes.

Personaliza `RELATOS_SUBTITLE` y `RELATOS_DESCRIPTION` en `relatosconf.py`; el título y la autoría se comparten con la configuración de `pelicanconf.py`. Para trabajar con relatos:

```bash
make dev-relatos
SITEURL=https://ejemplo.com/relatos make build-relatos
```

La vista previa se genera en `output-relatos-dev/` y la publicación en `output-relatos/`, separadas del modo novela. No publiques la vista previa. Como en novela, la salida de producción no se limpia automáticamente: revisa páginas antiguas después de renombrar o eliminar relatos.

Al compartir la portada o un relato se generan metadatos Open Graph y Twitter Cards. `RELATOS_SOCIAL_IMAGE` en `relatosconf.py` determina la imagen al compartir la portada y la alternativa para relatos sin `Banner`; por defecto usa `images/main.jpeg`. El subtítulo del relato se usa como descripción, o la descripción general si no tiene subtítulo. Usa `SITEURL` con la dirección pública completa al generar el sitio: las redes necesitan URLs absolutas y acceso público a las imágenes. Pueden conservar vistas previas anteriores en caché.

### Optimización de imágenes

Al generar novela o relatos, tanto en desarrollo como en producción, se optimizan las copias JPEG, PNG y WebP de `content/images/`. Se conservan las rutas, los formatos y los originales; los archivos animados y los formatos no compatibles se copian sin cambios. Las imágenes de más de 2000 píxeles de ancho se reducen proporcionalmente. `IMAGE_MAX_WIDTH` e `IMAGE_QUALITY` en `pelicanconf.py` permiten cambiar el ancho máximo y la calidad JPEG/WebP (1–100). Para imágenes que no necesitan reducirse se conserva el original si comprimirlo no reduce su tamaño.

La optimización reduce el peso servido desde la salida, no el tamaño de las imágenes originales en el repositorio. Si se cambia una imagen manteniendo su URL, los navegadores o redes sociales pueden seguir mostrando una versión en caché.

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

La primera versión admite Markdown estándar con una excepción: un salto de línea simple se conserva como salto de línea, igual que en la vista de Obsidian, en lugar de unir las dos líneas en un mismo párrafo. Deja una línea en blanco para separar párrafos. Las directivas `:::transmision`, `:::acotacion` y `:::nota` de `base/` todavía no están implementadas.

## Pruebas

```bash
make test
```
