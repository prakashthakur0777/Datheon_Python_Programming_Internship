# Automated File Organizer & Cleanup Utility

A small Python CLI utility that sorts files in a target folder into category subfolders (`Documents`, `Images`, `Videos`, `Archives`, `Code`, and `Others`) using only the Python 3 standard library (`os`, `shutil`, `pathlib`).

## What It Does
- Scans a directory with `os.scandir()` without recursing into existing subfolders.
- Maps file extensions to target folders via `EXTENSION_MAP`.
- Moves files with `shutil.move()` and renames duplicates (`file_1.ext`, `file_2.ext`) instead of overwriting.
- Catches `FileExistsError`, `PermissionError`, and `OSError` per file so one locked file does not stop the run.
- Prints a short summary of moved files, renamed collisions, skipped folders, and errors.

## How to Run
```bash
python organizer.py