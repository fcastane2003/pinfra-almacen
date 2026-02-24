#!/usr/bin/env python3
"""
Comparador y restaurador de archivos desde un respaldo.
- Compara árbol de `backup_dir` con `workspace_dir`.
- Para cada archivo diferente (o faltante) copia desde backup al workspace.
- Antes de sobrescribir crea copia de seguridad del archivo actual como `<name>.bak_TIMESTAMP`.
- Omite archivos con extensiones de base de datos (.db, .sqlite) y la propia carpeta de respaldos.
"""
import argparse
import os
import shutil
import time
from filecmp import cmp

SKIP_EXT = {".db", ".sqlite", ".db-journal", ".sqlite3"}


def should_skip(path):
    ext = os.path.splitext(path)[1].lower()
    return ext in SKIP_EXT


def main(backup_dir, workspace_dir, dry_run=False):
    restored = []
    backed_up = []
    for root, dirs, files in os.walk(backup_dir):
        # Avoid walking into nested backups inside backup
        rel_root = os.path.relpath(root, backup_dir)
        if rel_root.startswith("respaldos"):
            continue

        for f in files:
            backup_path = os.path.join(root, f)
            # Compute target path in workspace preserving relative structure
            rel_path = os.path.relpath(backup_path, backup_dir)
            target_path = os.path.join(workspace_dir, rel_path)

            # Skip DB files
            if should_skip(backup_path):
                continue

            # Ensure target directory exists
            target_dir = os.path.dirname(target_path)
            if not os.path.exists(target_dir):
                if not dry_run:
                    os.makedirs(target_dir, exist_ok=True)

            # If target doesn't exist, copy
            if not os.path.exists(target_path):
                if not dry_run:
                    shutil.copy2(backup_path, target_path)
                restored.append(rel_path)
                continue

            # If both exist, compare content (binary compare)
            try:
                same = cmp(backup_path, target_path, shallow=False)
            except Exception:
                same = False

            if not same:
                # Backup current file
                ts = time.strftime("%Y%m%d_%H%M%S")
                bak_path = target_path + f".bak_{ts}"
                if not dry_run:
                    shutil.copy2(target_path, bak_path)
                    shutil.copy2(backup_path, target_path)
                backed_up.append(bak_path)
                restored.append(rel_path)

    print("\nResumen:")
    print("Archivos restaurados desde respaldo:")
    for r in restored:
        print(" -", r)
    print("\nCopias de seguridad creadas:")
    for b in backed_up:
        print(" -", b)

    print("\nTotal restaurados:", len(restored))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--backup", required=True, help="Carpeta de respaldo (ruta absoluta o relativa)"
    )
    parser.add_argument(
        "--workspace", required=True, help="Carpeta workspace a restaurar"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="No realizará cambios, solo listará diferencias",
    )
    args = parser.parse_args()
    main(args.backup, args.workspace, dry_run=args.dry_run)
