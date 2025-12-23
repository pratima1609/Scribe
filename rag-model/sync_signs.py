"""
Synchronize ISL word signs folder with the RAG vector store.
This script ensures all local sign assets are indexed in the vector database
for accurate semantic search and retrieval.
"""
import argparse
from pathlib import Path
from typing import Set, List, Dict
import sys

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent))

import config
from rag_engine import get_rag_engine
from vector_store import get_vector_store

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".mp4", ".mov"}


def derive_gloss_from_path(path: Path) -> str:
    """Extract gloss name from file path, normalizing to uppercase."""
    stem = path.stem
    # Normalize: replace underscores/hyphens with spaces, uppercase
    stem = stem.replace("_", " ").replace("-", " ")
    stem = " ".join(stem.split())  # normalize whitespace
    # Convert back to hyphenated format for compound glosses
    return stem.strip().upper().replace(" ", "-")


def get_local_sign_files(folder: Path) -> Dict[str, Path]:
    """Get all sign files from folder, indexed by normalized gloss."""
    signs = {}
    if not folder.exists():
        print(f"Warning: Signs folder not found: {folder}")
        return signs
    
    for path in folder.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTS:
            gloss = derive_gloss_from_path(path)
            signs[gloss] = path
            # Also add variations
            signs[gloss.replace("-", " ")] = path
            signs[gloss.replace("-", "")] = path
    
    return signs


def sync_signs(
    signs_folder: Path,
    language: str = "ISL",
    dry_run: bool = False,
    force_update: bool = False
) -> Dict[str, int]:
    """
    Synchronize signs folder with vector store.
    
    Args:
        signs_folder: Path to the signs folder
        language: Sign language code (ISL, ASL, BSL)
        dry_run: If True, only report what would be done
        force_update: If True, update existing entries
    
    Returns:
        Statistics dictionary with counts
    """
    stats = {"added": 0, "updated": 0, "skipped": 0, "errors": 0}
    
    print(f"Synchronizing signs from: {signs_folder}")
    print(f"Language: {language}")
    print(f"Dry run: {dry_run}")
    print()
    
    # Get local sign files
    local_signs = get_local_sign_files(signs_folder)
    print(f"Found {len(local_signs)} local sign files")
    
    if not local_signs:
        print("No sign files found to sync.")
        return stats
    
    # Initialize RAG engine
    rag = get_rag_engine()
    vector_store = rag.vector_store
    
    # Get existing signs in vector store
    existing_signs = vector_store.list_all_signs()
    existing_glosses = {s["gloss"].upper() for s in existing_signs}
    print(f"Vector store has {len(existing_glosses)} existing signs")
    print()
    
    # Process each local sign
    signs_to_add = []
    
    for gloss, path in local_signs.items():
        normalized_gloss = gloss.upper()
        
        # Skip duplicates (we may have multiple keys pointing to same file)
        if normalized_gloss in [s["gloss"] for s in signs_to_add]:
            continue
        
        if normalized_gloss in existing_glosses:
            if force_update:
                stats["updated"] += 1
                if not dry_run:
                    # Delete and re-add
                    sign_id = f"{language}_{normalized_gloss}"
                    try:
                        vector_store.delete_sign(sign_id)
                    except:
                        pass
                    signs_to_add.append({
                        "gloss": normalized_gloss,
                        "language": language,
                        "illustration_url": f"/signs/{path.name}",
                        "type": "image",
                        "description": f"ISL sign for {normalized_gloss.replace('-', ' ').title()}",
                    })
                print(f"  [UPDATE] {normalized_gloss}")
            else:
                stats["skipped"] += 1
                # print(f"  [SKIP] {normalized_gloss} (already exists)")
        else:
            stats["added"] += 1
            signs_to_add.append({
                "gloss": normalized_gloss,
                "language": language,
                "illustration_url": f"/signs/{path.name}",
                "type": "image",
                "description": f"ISL sign for {normalized_gloss.replace('-', ' ').title()}",
            })
            print(f"  [ADD] {normalized_gloss}")
    
    # Batch add new signs
    if signs_to_add and not dry_run:
        try:
            rag.add_signs_batch(signs_to_add)
            print(f"\nSuccessfully added {len(signs_to_add)} signs to vector store")
        except Exception as e:
            print(f"\nError adding signs: {e}")
            stats["errors"] = len(signs_to_add)
            stats["added"] = 0
    
    # Print summary
    print("\n" + "=" * 50)
    print("Sync Summary:")
    print(f"  Added:   {stats['added']}")
    print(f"  Updated: {stats['updated']}")
    print(f"  Skipped: {stats['skipped']}")
    print(f"  Errors:  {stats['errors']}")
    print("=" * 50)
    
    return stats


def verify_sync(signs_folder: Path, language: str = "ISL") -> None:
    """Verify that signs are correctly synced."""
    print("Verifying sync...")
    
    local_signs = get_local_sign_files(signs_folder)
    vector_store = get_vector_store()
    
    missing = []
    for gloss in local_signs.keys():
        result = vector_store.search(gloss, top_k=1, language=language)
        if not result or result[0]["similarity"] < 0.8:
            missing.append(gloss)
    
    if missing:
        print(f"\nMissing or low-similarity signs ({len(missing)}):")
        for g in missing[:20]:  # Show first 20
            print(f"  - {g}")
        if len(missing) > 20:
            print(f"  ... and {len(missing) - 20} more")
    else:
        print("All local signs are properly indexed in the vector store!")


def main():
    parser = argparse.ArgumentParser(
        description="Synchronize ISL word signs folder with the RAG vector store"
    )
    parser.add_argument(
        "--folder",
        type=Path,
        default=Path(config.ISL_SIGNS_DIR),
        help="Path to signs folder (default: ISL word signs)"
    )
    parser.add_argument(
        "--language",
        default="ISL",
        choices=["ISL", "ASL", "BSL"],
        help="Sign language code"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only show what would be done, don't make changes"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force update existing entries"
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify sync after completion"
    )
    
    args = parser.parse_args()
    
    if not args.folder.exists():
        print(f"Error: Signs folder not found: {args.folder}")
        sys.exit(1)
    
    sync_signs(args.folder, args.language, args.dry_run, args.force)
    
    if args.verify:
        verify_sync(args.folder, args.language)


if __name__ == "__main__":
    main()
