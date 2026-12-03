import os

from relatosconf import *  # noqa: F403

SITEURL = os.environ.get("SITEURL", "").rstrip("/")
RELATIVE_URLS = False
DRAFT_SAVE_AS = ""
