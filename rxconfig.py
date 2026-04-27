from pathlib import Path
import os
import tempfile

import reflex as rx
from reflex_base.plugins.sitemap import SitemapPlugin


os.environ.setdefault(
    "REFLEX_UPLOADED_FILES_DIR",
    str(Path(tempfile.gettempdir()) / "pushupai_reflex_uploads"),
)

config = rx.Config(
    app_name="reflex_frontend",
    disable_plugins=[SitemapPlugin],
)
