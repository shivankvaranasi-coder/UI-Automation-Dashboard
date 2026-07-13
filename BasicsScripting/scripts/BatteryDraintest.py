import subprocess
import time
from datetime import datetime

# --------------------------------
# SETTINGS
# --------------------------------
interval = 30   # seconds between readings

print("================================")
print(" BATTERY DRAIN OBSERVATION ")
print("================================")

try:

    while True:

        # Read battery information
        output = subprocess.check_output(
            "adb shell dumpsys battery",
            shell=True
        ).decode()

        # Extract useful fields
        level = "Unknown"
        status = "Unknown"
        temp = "Unknown"
        voltage = "Unknown"

        for line in output.splitlines():

            line = line.strip()

            if line.startswith("level:"):
                level = line.split(":")[1].strip()

            elif line.startswith("status:"):
                status = line.split(":")[1].strip()

            elif line.startswith("temperature:"):
                temp_raw = line.split(":")[1].strip()
                temp = str(float(temp_raw) / 10) + " °C"

            elif line.startswith("voltage:"):
                voltage = line.split(":")[1].strip() + " mV"

        # Timestamp
        current_time = datetime.now().strftime("%H:%M:%S")

        # Display
        print("\n--------------------------------")
        print(f"TIME         : {current_time}")
        print(f"BATTERY      : {level}%")
        print(f"STATUS       : {status}")
        print(f"TEMPERATURE  : {temp}")
        print(f"VOLTAGE      : {voltage}")

        # Wait before next observation
        time.sleep(interval)

except KeyboardInterrupt:

    print("\n\n[MONITOR STOPPED]")