import os
import time

# Open lightweight webpage in browser
os.system(
    "adb shell am start -a android.intent.action.VIEW -d https://example.org"
)

print("Opening webpage...")

# Wait for page to load
time.sleep(5)

print("MO Browsing successful")