from flask import Flask, request, redirect, url_for, render_template
import os
import re
import subprocess

app = Flask(__name__)

# Radio alarm (Sonos, run by cron via ~/alarm.sh): while this file exists, alarm.sh skips the alarm.
ALARM_DISABLED_FLAG = os.path.expanduser("~/alarm_disabled")

def alarm_times():
    """Return the HH:MM times of the alarm.sh cron jobs, e.g. ['06:30', '07:00']."""
    try:
        cron = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return []
    times = []
    for line in cron.splitlines():
        m = re.match(r"\s*(\d+)\s+(\d+)\s.*alarm\.sh", line)
        if m:
            times.append(f"{int(m.group(2)):02d}:{int(m.group(1)):02d}")
    return times

@app.route("/")
def home():
    return render_template('index.html',
                           alarm_on=not os.path.exists(ALARM_DISABLED_FLAG),
                           alarm_times=alarm_times())

@app.route("/alarmToggle", methods=["POST"])
def alarm_toggle():
    if os.path.exists(ALARM_DISABLED_FLAG):
        os.remove(ALARM_DISABLED_FLAG)
    else:
        open(ALARM_DISABLED_FLAG, "w").close()
    return redirect(url_for("home"))

@app.route("/powerOn", methods=["POST"])
def powerOn():
    # Command to switch USB power on
    os.system("echo '1-1' | sudo tee /sys/bus/usb/drivers/usb/bind")
    return redirect(url_for("home"))

@app.route("/powerOff", methods=["POST"])
def powerOff():
    # Command to switch USB power off
    os.system("echo '1-1' | sudo tee /sys/bus/usb/drivers/usb/unbind")
    return redirect(url_for("home"))

@app.route('/shutdownPi', methods=['POST'])
def shutdown_pi():
    # Add your logic to safely shut down the Raspberry Pi
    os.system("sudo shutdown now")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
