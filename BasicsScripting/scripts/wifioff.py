#This is the script to turn wifi off.
import os
print ('WIFI is being turned off...')
os.system("adb shell svc wifi disable")
print ('WIFI is turned off successfully.')