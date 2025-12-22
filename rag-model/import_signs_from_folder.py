"""
Bulk-import sign illustrations from a local folder into the vector store.
Each file name becomes the gloss (uppercased, spaces/underscores -> hyphens).
"""
import argparse
from pathlib import Path
from rag_engine import get_rag_engine

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".mp4", ".mov"}

def derive_gloss_from_path(path: Path) -> str:
    stem = path.stem.replace("_", " ").replace("-", " ")
    stem = " ".join(stem.split())  # normalize whitespace
    return stem.strip().upper().replace(" ", "-")

def import_folder(folder: Path, language: str, media_type: str) -> None:
    rag = get_rag_engine()
    added = 0
    skipped = 0

    files = [p for p in folder.iterdir() if p.suffix.lower() in SUPPORTED_EXTS and p.is_file()]
    if not files:
        print(f"No supported media files found in {folder}")
        return

    for path in files:
        gloss = derive_gloss_from_path(path)
        existing = rag.vector_store.get_sign_by_gloss(gloss, language)
        if existing:
            print(f"Skipping existing sign: {language}_{gloss}")
            skipped += 1
            continue

        sign_data = {
            "gloss": gloss,
            "language": language,
            "illustration_url": str(path.resolve()),
            "type": media_type,
            "handshape": "",
            "motion": "",
            "description": ""
        }
        rag.add_sign_to_database(sign_data)
        print(f"Added {language}_{gloss}")
        added += 1

    print(f"Done. Added {added}, skipped {skipped}.")

def main():
    parser = argparse.ArgumentParser(description="Import sign illustration files into the vector store")
    parser.add_argument("folder", type=Path, help="Folder containing sign illustration files")
    parser.add_argument("--language", default="ISL", help="Sign language code (default: ISL)")
    parser.add_argument("--type", default="image", choices=["image", "gif", "video", "svg"], help="Media type for the illustrations")
    args = parser.parse_args()

    if not args.folder.exists() or not args.folder.is_dir():
        raise SystemExit(f"Folder not found: {args.folder}")

    import_folder(args.folder, args.language.upper(), args.type)

if __name__ == "__main__":
    main()
