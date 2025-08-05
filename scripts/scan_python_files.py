import os
import datetime
import glob
import zipfile

ROOT_DIR = "."
IGNORE_DIRS = {"venv", ".git", "__pycache__", ".mypy_cache", ".vscode"}
OUTPUT_DIR = "logs/code_dumps"
EXTRA_JSON_DIRS = ["data/watchlists", "logs"]

os.makedirs(OUTPUT_DIR, exist_ok=True)

# 🕓 زمان اجرا
timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
txt_name = f"ALL_CODE_{timestamp}.txt"
zip_name = f"ALL_CODE_{timestamp}.zip"

txt_path = os.path.join(OUTPUT_DIR, txt_name)
zip_path = os.path.join(OUTPUT_DIR, zip_name)

# ✍️ نوشتن فایل متنی
count_files = 0
error_files = []

with open(txt_path, "w", encoding="utf-8") as out:
    out.write(f"🕓 Timestamp: {timestamp}\n")
    out.write(f"📁 Root Directory: {ROOT_DIR}\n")
    out.write("-" * 40 + "\n")

    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for filename in filenames:
            if filename.endswith(".py"):
                full_path = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(full_path, ROOT_DIR)
                count_files += 1

                out.write(f"\n📄 {rel_path}\n")
                out.write("-" * (len(rel_path) + 5) + "\n")

                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        out.write(f.read())
                except Exception as e:
                    out.write(f"[❌ Error reading file: {e}]\n")
                    error_files.append(rel_path)

    out.write("\n\n🧩 SUMMARY\n")
    out.write("----------\n")
    out.write(f"✅ Python files scanned: {count_files}\n")
    out.write(f"❌ Files with read error: {len(error_files)}\n")
    for err in error_files:
        out.write(f"  - {err}\n")

    out.write("\n\n🧪 آخرین JSONها (۵ فایل آخر):\n")
    for folder in EXTRA_JSON_DIRS:
        out.write(f"\n📂 {folder}:\n")
        if os.path.isdir(folder):
            files = sorted(glob.glob(os.path.join(folder, "*.json")), reverse=True)
            for path in files[:5]:
                out.write(f" - {os.path.basename(path)}\n")
        else:
            out.write(" (پوشه وجود ندارد)\n")

# 📦 تبدیل به ZIP
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
    zipf.write(txt_path, arcname=txt_name)

# ✅ پاک‌کردن نسخه txt (اختیاری – برای تمیزکاری)
os.remove(txt_path)

print(f"✅ کدها فشرده‌شده ذخیره شدند در: {zip_path}")
