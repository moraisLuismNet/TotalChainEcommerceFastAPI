import os
from pathlib import Path
from urllib.parse import quote, unquote

from src.core.config.settings import settings


def resolve_product_image(image_name: str | None) -> str:
    candidates = [
        settings.UPLOAD_DIRECTORY,
        str(Path(settings.REFERENCE_REPO_ROOT) / "img" / "products"),
        str(Path(settings.BASE_DIR) / "img" / "products"),
    ]
    if image_name:
        clean = os.path.basename(unquote(image_name))
        for folder in candidates:
            if not folder:
                continue
            candidate = os.path.join(folder, clean)
            if os.path.isfile(candidate):
                return candidate
    for folder in candidates:
        if not folder:
            continue
        fallback = os.path.join(folder, "default_product.webp")
        if os.path.isfile(fallback):
            return fallback
        if os.path.isdir(folder):
            for entry in sorted(os.listdir(folder)):
                if entry.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                    return os.path.join(folder, entry)
    return os.path.join(candidates[2] if candidates[2] else candidates[0], "default_product.webp")