"""Domain 3 -- File Organization.

Single source of truth for the File Organization domain. Reports exposure of
sensitive and credential documents plus folder clutter. Only counts are kept;
file names are read transiently and never persisted.
"""

import os

from habbitsentry.config import (
    SENSITIVE_KEYWORDS,
    CREDENTIAL_KEYWORDS,
    CREDENTIAL_DOC_EXTENSIONS,
    ARCHIVE_EXTENSIONS,
)

# Higher-risk, user-visible locations where exposure rules apply.
_EXPOSED_FOLDERS = {"Desktop", "Downloads"}


def extract_file_organization(ctx):
    result = {
        "credential_files_exposed": 0,       # credential docs in Desktop/Downloads
        "sensitive_files_desktop": 0,
        "sensitive_files_downloads": 0,
        "sensitive_files_documents": 0,
        "unencrypted_archives_exposed": 0,   # archives in Desktop/Downloads
        "desktop_file_count": 0,
        "downloads_file_count": 0,
        "documents_file_count": 0,
    }

    folders = {
        "Desktop": ctx.home_dir / "Desktop",
        "Downloads": ctx.home_dir / "Downloads",
        "Documents": ctx.home_dir / "Documents",
    }

    for fname, fpath in folders.items():
        if not fpath.exists():
            continue
        try:
            for item in os.listdir(fpath):
                full = fpath / item
                if not full.is_file():
                    continue

                if fname == "Desktop":
                    result["desktop_file_count"] += 1
                elif fname == "Downloads":
                    result["downloads_file_count"] += 1
                else:
                    result["documents_file_count"] += 1

                tokens = ctx.tokenize(item)
                lower = item.lower()

                if tokens & SENSITIVE_KEYWORDS:
                    result[f"sensitive_files_{fname.lower()}"] += 1

                if (tokens & CREDENTIAL_KEYWORDS
                        and lower.endswith(CREDENTIAL_DOC_EXTENSIONS)
                        and fname in _EXPOSED_FOLDERS):
                    result["credential_files_exposed"] += 1

                if lower.endswith(ARCHIVE_EXTENSIONS) and fname in _EXPOSED_FOLDERS:
                    result["unencrypted_archives_exposed"] += 1
        except Exception:
            pass

    return result
