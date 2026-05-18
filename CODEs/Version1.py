import subprocess
import re
import time
import pandas as pd
from datetime import datetime

# =========================
# USER INPUT
# =========================
LOCATION_X = float(input("Enter Location X: "))
LOCATION_Y = float(input("Enter Location Y: "))

# =========================
# CONFIG
# =========================
SAMPLE_INTERVAL = 2
OUTPUT_FILE = "rssi_log.xlsx"

data = []

# =========================
# GET TRUE RSSI FROM NETSH
# =========================
def get_rssi():
    try:
        result = subprocess.check_output(
            "netsh wlan show interfaces",
            shell=True
        ).decode(errors="ignore")

        # Extract REAL RSSI (dBm)
        rssi_match = re.search(r"Rssi\s*:\s*(-?\d+)", result)

        if rssi_match:
            return int(rssi_match.group(1))

        return None

    except Exception as e:
        print("Netsh error:", e)
        return None


# =========================
# MAIN LOOP
# =========================
print("\nStarting RSSI logging (TRUE netsh Rssi method)...\n")

try:
    while True:
        rssi = get_rssi()

        if rssi is not None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            data.append({
                "Location X": LOCATION_X,
                "Location Y": LOCATION_Y,
                "Timestamp": timestamp,
                "RSSI": rssi
            })

            print(f"{timestamp} | X:{LOCATION_X}, Y:{LOCATION_Y}, RSSI:{rssi} dBm")

        else:
            print("RSSI not found (adapter may not expose Rssi field)")

        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nStopping and saving data...")

    df = pd.DataFrame(data)
    df.to_excel(OUTPUT_FILE, index=False)

    print(f"Saved to {OUTPUT_FILE}")