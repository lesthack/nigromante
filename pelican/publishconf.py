import os

from pelicanconf import *  # noqa: F403

# Dirección pública sin barra final, por ejemplo https://ejemplo.com/novela.
SITEURL = os.environ.get("SITEURL", "").rstrip("/")
RELATIVE_URLS = False
FEED_ALL_ATOM = None
DRAFT_SAVE_AS = ""
