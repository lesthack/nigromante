from pelicanconf import *  # noqa: F403

# El modo relatos es independiente de la organización de capítulos.
THEME = str(ROOT / "themes" / "relatos")  # noqa: F405
ARTICLE_PATHS = ["relatos"]
STATIC_PATHS = ["images", "audio"]
ARTICLE_URL = "relatos/{slug}/"
ARTICLE_SAVE_AS = "relatos/{slug}/index.html"
OUTPUT_PATH = str(ROOT / "output-relatos")  # noqa: F405
PLUGINS = ["optimize_images"]

RELATOS_SUBTITLE = "Una colección de relatos"
RELATOS_DESCRIPTION = "Historias independientes para leer y descubrir."
RELATOS_SOCIAL_IMAGE = "images/main.jpeg"
RELATOS_IMAGE_ALT = "Escritorio de estudio con libros, instrumentos y un cuaderno abierto"
