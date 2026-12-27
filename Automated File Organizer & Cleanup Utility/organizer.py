import os
import shutil
from pathlib import Path

EXTENSION_MAP = {
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".csv": "Documents",
    ".xlsx": "Documents",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".webp": "Images",
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".mov": "Videos",
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".py": "Code",
    ".c": "Code",
    ".cpp": "Code",
    ".html": "Code",
    ".css": "Code",
    ".js": "Code",
    ".json": "Code",
}


def get_unique_path(dest_dir, filename):
    target = dest_dir / filename
    if not target.exists():
        return target

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    count = 1

    while True:
        new_name = f"{stem}_{count}{suffix}"
        candidate = dest_dir / new_name
        if not candidate.exists():
            return candidate
        count += 1


def organize_folder(target_dir):
    stats = {
        "moved": 0,
        "renamed": 0,
        "skipped_dirs": 0,
        "errors": 0,
    }

    if not target_dir.exists() or not target_dir.is_dir():
        print(f"Folder not found: {target_dir}")
        return stats

    script_path = Path(__file__).resolve()

    with os.scandir(target_dir) as entries:
        for entry in entries:
            if entry.is_dir(follow_symlinks=False):
                stats["skipped_dirs"] += 1
                continue

            src = Path(entry.path)
            if src.resolve() == script_path:
                continue

            ext = src.suffix.lower()
            category = EXTENSION_MAP.get(ext, "Others")
            dest_dir = target_dir / category

            try:
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest = get_unique_path(dest_dir, src.name)

                if dest.name != src.name:
                    stats["renamed"] += 1

                shutil.move(str(src), str(dest))
                stats["moved"] += 1
                print(f"MOVED: {src.name} -> {category}/{dest.name}")

            except (FileExistsError, PermissionError, OSError) as e:
                stats["errors"] += 1
                print(f"ERROR: {src.name} ({e})")

    return stats


def main():
    folder_input = input("Enter folder path to organize: ").strip().strip('"')
    if not folder_input:
        print("No path entered.")
        return

    target_dir = Path(folder_input).expanduser()
    stats = organize_folder(target_dir)

    print("\n--- Summary ---")
    print(f"Files moved:        {stats['moved']}")
    print(f"Collisions renamed: {stats['renamed']}")
    print(f"Folders skipped:    {stats['skipped_dirs']}")
    print(f"Errors:             {stats['errors']}")


if __name__ == "__main__":
    main()