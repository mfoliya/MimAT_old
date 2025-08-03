# scripts/forever_runner.py

import subprocess
import time
import os
from datetime import datetime

SCRIPT_PATH = os.path.abspath("bots/channel_listener.py")
PROJECT_ROOT = os.path.abspath(".")

def run_forever():
    while True:
        print(f"\n🌀 اجرای مجدد در: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        try:
            subprocess.run(
                ["python", SCRIPT_PATH],
                env={**os.environ, "PYTHONPATH": PROJECT_ROOT}
            )
        except Exception as e:
            print(f"❌ خطا در اجرای listener: {e}")
        
        print("🔄 تلاش برای اجرای مجدد پس از 5 ثانیه...\n")
        time.sleep(5)


if __name__ == "__main__":
    run_forever()
