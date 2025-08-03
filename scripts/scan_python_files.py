# scripts/scan_python_files.py

import os

ROOT_DIR = "."  # مسیر پروژه
IGNORE_DIRS = {"venv", ".git", "__pycache__", ".mypy_cache", ".vscode"}

output_path = "ALL_CODE_DUMP.txt"

with open(output_path, "w", encoding="utf-8") as out:
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        # فیلتر دایرکتوری‌های مزاحم
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for filename in filenames:
            if filename.endswith(".py"):
                full_path = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(full_path, ROOT_DIR)

                out.write(f"\n📁 {rel_path}\n")
                out.write("-" * (len(rel_path) + 6) + "\n")

                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        out.write(f.read())
                except Exception as e:
                    out.write(f"[❌ خطا در خواندن فایل: {e}]\n")

                out.write("\n\n")

print(f"✅ تمام کدها ذخیره شدند در: {output_path}")
