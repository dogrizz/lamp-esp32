# What is this
Just some code to run LED strip using sunrise/sunset data using esp32.

# Setup
Need esp32.
Flash it with micropython.

Use below to set up secrets through nvs:
```
from esp32 import NVS

nvs = NVS("wifi")
nvs.set_blob("ssid", b"wifi_ssid")
nvs.set_blob("pass", b"wifi_pass")
nvs.commit()

nvs = NVS("weather")
nvs.set_blob("api_key", b"openweatherapikey")
nvs.commit()
```
`
Run it once and then you can play around with the project.

Non-secret settings (coordinates, LED wiring, colour, smaug URL, schedule) live in `config.json`
on the device. Copy `config.example.json` to `config.json`, adjust it and upload with `just config`.
`just deploy` only copies code, so it never overwrites the config.

With most editors if you want to see documentation on micropython apis set
`poetry config virtualenvs.in-project true` before running `poetry install`.
Otherwise adjust `pyrightconfig.json` to include your venv location

WiFi is only up during the daily sync (at boot and 02:00 UTC): NTP, sunrise/sunset fetch,
then a status report is POSTed to smaug (`SMAUG_URL` in `main.py`) as device `lamp`.
Check it at `http://<smaug_host>:8086/view?device=lamp`.

Status LED: solid = syncing, blinking = last sync failed and retrying, off = idle.
