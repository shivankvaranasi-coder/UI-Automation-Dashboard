import os

print("Checking internet connectivity...")

result = os.system(
    "adb shell ping -c 1 facebook.com"
)
##Now let us validate the internet
if result == 0:
    print(" Internet Available")
else:
    print(" Internet Not Available")