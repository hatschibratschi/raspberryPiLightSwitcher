# Flask infos

## Install

```
sudo apt update
sudo apt install python3-pip
cd git/raspberryPiLightSwitcher
python3 -m venv flaskEnv
source flaskEnv/bin/activate
pip3 install flask
```

## Allow Flask to Execute the Command Without Password Prompt

To avoid being prompted for a password when running the command, you can configure sudo to allow the tee command without a password:

Edit the sudoers file:
```
sudo visudo
```

Add the following line to the end of the file:
```
www-data ALL=(ALL) NOPASSWD: /usr/bin/tee /sys/bus/usb/drivers/usb/unbind
```

Replace www-data with your username if necessary.

## Run flask server

`python3 app.py`

## Start as a service

```
sudo vim /etc/systemd/system/flaskapp.service
```

```
[Unit]
   Description=Flask App
   After=network.target

   [Service]
   User=pi
   WorkingDirectory=/home/pi/git/raspberryPiLightSwitcher
   ExecStart=/home/pi/git/raspberryPiLightSwitcher/flaskEnv/bin/python3 /home/pi/git/raspberryPiLightSwitcher/flask/flaskSwitchUsbPower.py 
   Restart=always
   Environment="FLASK_APP=flaskSwitchUsbPower.py"
   Environment="FLASK_ENV=test"
   StandardOutput=null

   [Install]
   WantedBy=multi-user.target
```

After creating the service file, enable and start it:

Reload systemd to recognize the new service:

```
sudo systemctl daemon-reload
```

Enable the Flask app service to start on boot:
```
sudo systemctl enable flaskapp.service
```

Start and restart the service immediately:
```
sudo systemctl start flaskapp.service
sudo systemctl restart flaskapp.service
```

Check the status to ensure it's running:
```
sudo systemctl status flaskapp.service
```

## Radio alarm switch

The page has an ON/OFF switch for the Sonos radio alarm. The alarm itself is not part of this repo; it lives in the home folder of user `pi`:

- `crontab -l` (user `pi`) calls `~/alarm.sh <macro>` at 06:30, 07:00 and 07:32
- `~/alarm.sh` runs the macro on the local SoCo-CLI HTTP API (`http://localhost:8000/macro/<macro>`) and logs to `~/alarm.log`
- the macros are defined in `~/sonos_macros.txt`

The switch does not touch the crontab. It creates or deletes the flag file `~/alarm_disabled` (route `POST /alarmToggle`). While the file exists, `alarm.sh` skips the alarm and writes `skipped: alarm switched off` to the log. The page shows the alarm times, read from the `alarm.sh` lines in the crontab.

This check has to be at the top of `~/alarm.sh`, right after the `LOG=` line:

```
# Switched off via the web page (http://pi4.local:8080/): skip the alarm while this file exists
if [ -e "$HOME/alarm_disabled" ]; then
    echo "$(date "+%F %T") $1 skipped: alarm switched off" >> "$LOG"
    exit 0
fi
```

Switch the alarm off or on from the shell:

```
touch ~/alarm_disabled   # off
rm ~/alarm_disabled      # on
```

The Flask service has to run as user `pi` (see the service file above), so that `~` and `crontab -l` point to the alarm files.
