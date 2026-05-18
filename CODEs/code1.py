import subprocess
import re
import time
import pandas as pd
from datetime import datetime
import os

# =========================================================
# CAMPUS WIFI RSSI LOGGER
# =========================================================
# What this script does:
# 1. Reads REAL RSSI values from Windows Wi-Fi interface
# 2. Averages multiple readings for stability
# 3. Automatically records:
#       - Location
#       - Time
#       - RSSI
#       - SSID
#       - Band
#       - Channel
# 4. Saves everything into an Excel file
#
# HOW TO STOP:
# Press CTRL + C
#
# REQUIREMENTS:
# pip install pandas openpyxl
# =========================================================


# -----------------------------
# USER INPUT
# -----------------------------
location = input("Enter location name: ")

# -----------------------------
# SETTINGS
# -----------------------------
READINGS_PER_SAMPLE = 5
DELAY_BETWEEN_READINGS = 1
LOG_INTERVAL = 5

# -----------------------------
# STORAGE
# -----------------------------
data = []


# =========================================================
# FUNCTION: GET WIFI INFO
# =========================================================
def get_wifi_info():

    try:
        result = subprocess.check_output(
            "netsh wlan show interfaces",
            shell=True
        ).decode(errors="ignore")

        # -----------------------------
        # Extract RSSI
        # -----------------------------
        rssi_match = re.search(r"Rssi\s*:\s*(-?\d+)", result)
        rssi = int(rssi_match.group(1)) if rssi_match else None

        # -----------------------------
        # Extract SSID
        # -----------------------------
        ssid_match = re.search(r"^\s*SSID\s*:\s*(.+)$",
                               result,
                               re.MULTILINE)

        ssid = ssid_match.group(1).strip() if ssid_match else "Unknown"
        # -----------------------------
        # Extract BSSID
        # -----------------------------
        bssid_match = re.search(r"^\s*AP BSSID\s*:\s*(.+)$",
                                result,
                                re.MULTILINE)

        bssid = bssid_match.group(1).strip() if bssid_match else "Unknown"
        # -----------------------------
        # Extract Band
        # -----------------------------
        band_match = re.search(r"Band\s*:\s*(.+)", result)
        band = band_match.group(1).strip() if band_match else "Unknown"

        # -----------------------------
        # Extract Channel
        # -----------------------------
        channel_match = re.search(r"Channel\s*:\s*(\d+)", result)
        channel = channel_match.group(1) if channel_match else "Unknown"

        return {
            "rssi": rssi,
            "ssid": ssid,
            "bssid": bssid,
            "band": band,
            "channel": channel
        }

    except Exception as e:
        print("Error reading Wi-Fi data:", e)
        return None


# =========================================================
# FUNCTION: GET STABLE AVERAGED RSSI
# =========================================================
def get_average_rssi():

    readings = []

    wifi_info = None

    for i in range(READINGS_PER_SAMPLE):

        wifi_info = get_wifi_info()

        if wifi_info and wifi_info["rssi"] is not None:
            readings.append(wifi_info["rssi"])

        time.sleep(DELAY_BETWEEN_READINGS)

    if len(readings) == 0:
        return None

    avg_rssi = round(sum(readings) / len(readings), 2)

    wifi_info["rssi"] = avg_rssi

    return wifi_info


# =========================================================
# MAIN LOGGER LOOP
# =========================================================
print("\n===================================")
print(" WIFI RSSI LOGGER STARTED")
print("===================================")
print("Location:", location)
print("Press CTRL + C to stop\n")

try:

    while True:

        wifi = get_average_rssi()

        if wifi:

            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            entry = {
                "Location": location,
                "Timestamp": current_time,
                "SSID": wifi["ssid"],
                "BSSID": wifi["bssid"],
                "RSSI_dBm": wifi["rssi"],
                "Band": wifi["band"],
                "Channel": wifi["channel"]
            }

            data.append(entry)

            # -----------------------------
            # DISPLAY LIVE DATA
            # -----------------------------
            print("-----------------------------------")
            print("Time     :", current_time)
            print("SSID     :", wifi["ssid"])
            print("BSSID    :", wifi["bssid"])
            print("RSSI     :", wifi["rssi"], "dBm")
            print("Band     :", wifi["band"])
            print("Channel  :", wifi["channel"])
            print("-----------------------------------\n")

        else:
            print("Could not read Wi-Fi signal.\n")

        time.sleep(LOG_INTERVAL)

# =========================================================
# SAVE TO EXCEL WHEN STOPPED
# =========================================================
except KeyboardInterrupt:

    print("\nStopping logger...")

    df = pd.DataFrame(data)

    filename = "wifi_signal_data.xlsx"

    # -----------------------------
    # Append if file exists
    # -----------------------------
    if os.path.exists(filename):

        old_df = pd.read_excel(filename)

        combined_df = pd.concat([old_df, df], ignore_index=True)

        combined_df.to_excel(filename, index=False)

    else:
        df.to_excel(filename, index=False)

    print(f"\nData saved to: {filename}")
    print("Done.")
