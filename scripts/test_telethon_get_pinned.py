# scripts/test_telethon_inspect.py

import sys
import importlib
import traceback

print("🧪 بررسی Telethon...\n")

def check_module_import():
    try:
        channels_module = importlib.import_module("telethon.tl.functions.channels")
        print("✅ ماژول telethon.tl.functions.channels با موفقیت import شد.")

        available_functions = dir(channels_module)
        print(f"\n📋 توابع موجود در channels.py:\n{', '.join(f for f in available_functions if not f.startswith('_'))}")

        if "GetFullChannel" in available_functions:
            print("\n✅ تابع GetFullChannel موجود است.")
        else:
            print("\n❌ تابع GetFullChannel در channels.py پیدا نشد.")
        
        try:
            from telethon.tl.functions.channels import GetFullChannel
            print("✅ از telethon.tl.functions.channels، تابع GetFullChannel با موفقیت import شد.")
        except Exception as inner_err:
            print("❌ خطا در import GetFullChannel:")
            traceback.print_exc()

    except ImportError as e:
        print("❌ مشکل در import ماژول:")
        traceback.print_exc()

if __name__ == "__main__":
    check_module_import()
