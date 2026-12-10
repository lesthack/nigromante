from pathlib import Path

ROOT = Path(__file__).resolve().parent

AUTHOR = "Jorge Hernández"
SITENAME = "Nigromante"
SITEURL = ""
PATH = str(ROOT / "content")
TIMEZONE = "America/Mexico_City"
DEFAULT_LANG = "es"
THEME = str(ROOT / "themes" / "novela")
OUTPUT_PATH = str(ROOT / "output")

ARTICLE_PATHS = ["chapters"]
PAGE_PATHS = []
STATIC_PATHS = ["images"]
ARTICLE_URL = "capitulos/{slug}/"
ARTICLE_SAVE_AS = "capitulos/{slug}/index.html"
DRAFT_URL = "borradores/{slug}/"
DRAFT_SAVE_AS = "borradores/{slug}/index.html"
INDEX_SAVE_AS = "index.html"
ARCHIVES_SAVE_AS = ""
AUTHORS_SAVE_AS = ""
CATEGORIES_SAVE_AS = ""
TAGS_SAVE_AS = ""
AUTHOR_SAVE_AS = ""
CATEGORY_SAVE_AS = ""
TAG_SAVE_AS = ""
# Pelican 4.12 necesita una categoría también para renderizar borradores,
# aunque no generemos páginas de categorías.
DEFAULT_METADATA = {"category": "Novela"}
FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None
TRANSLATION_FEED_ATOM = None
DEFAULT_PAGINATION = False
# Igual que la vista de Obsidian: un salto de línea simple se conserva al
# publicar en lugar de unir las dos líneas en el mismo párrafo.
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.codehilite": {"css_class": "highlight"},
        "markdown.extensions.extra": {},
        "markdown.extensions.meta": {},
        "markdown.extensions.nl2br": {},
    },
    "output_format": "html5",
}
DISPLAY_PAGES_ON_MENU = False
DELETE_OUTPUT_DIRECTORY = False

PLUGIN_PATHS = [str(ROOT / "plugins")]
PLUGINS = ["chapters", "optimize_images"]
IMAGE_MAX_WIDTH = 2000
IMAGE_QUALITY = 82

NOVEL_SUBTITLE = "Antología de cuentos y relatos"
NOVEL_SYNOPSIS = (
    "Una expedición parte hacia el espacio profundo tras detectar una anomalía "
    "gravitacional que desafía las previsiones de sus instrumentos."
)
NOVEL_COVER = "images/book_cover_kepler_1796309955880.jpg"
NOVEL_COVER_ALT = "Anillo orbital eclipsando una luna helada"
