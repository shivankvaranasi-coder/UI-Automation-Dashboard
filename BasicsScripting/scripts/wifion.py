import os

print("================================")
print(" WIFI CONTROL ")
print("================================")


print("\n[INFO] Turning WiFi ON...")

os.system("adb shell svc wifi enable")

print("[SUCCESS] WiFi Enabled")


