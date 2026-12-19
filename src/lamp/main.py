import time

import ujson
import uasyncio as asyncio
from errors import date_str
from esp32 import NVS
from led_mgr import LedManager
from led_runner import LedRunner
from smaug import SmaugReporter
from status_led import StatusLED
from sun_data import Coordinates, SunDataFetcher
from sync import Syncer
from time_sync import TimeSync
from wifi import WiFiManager

CONFIG_FILE = "config.json"  # see config.example.json, upload with `just config`


def load_config() -> dict:
    with open(CONFIG_FILE) as f:
        return ujson.load(f)


def get_str(nvs: NVS, key: str) -> str:
    buf = bytearray(128)
    nvs.get_blob(key, buf)
    return buf.rstrip(b"\x00").decode()


def color_str(color) -> str:
    r, g, b = color
    return f"(r:{r} g:{g} b:{b})"


def make_report(errors: list, errors_dropped: int) -> dict:
    return {
        "name": "Lamp",
        "status": led_manager.status,
        "time": {
            "localtime": date_str(time.localtime()),
            "last_sync": date_str(time_sync.last_sync),
        },
        "color": {
            "current": color_str(led_manager.current),
            "target": color_str(led_manager.color),
        },
        "plan": {"on": date_str(led._turn_on), "dim": date_str(led._dim)},
        "sync_attempts": syncer.attempts,
        "errors": errors,
        "errors_dropped": errors_dropped,
    }


config = load_config()
led_cfg = config["led"]
schedule = config["schedule_utc"]
nvs_wifi = NVS("wifi")
wifi = WiFiManager(get_str(nvs_wifi, "ssid"), get_str(nvs_wifi, "pass"))
time_sync = TimeSync()
nvs_weather = NVS("weather")
sun_data_fetcher = SunDataFetcher(
    get_str(nvs_weather, "api_key"), Coordinates(**config["coordinates"])
)
reporter = SmaugReporter(config["smaug_url"], config["device_id"])
syncer = Syncer(wifi, time_sync, sun_data_fetcher, reporter, make_report)
status_led = StatusLED(config["status_led_pin"])
led_manager = LedManager(
    led_pin=led_cfg["pin"],
    number_of_leds=led_cfg["count"],
    color=tuple(led_cfg["color"]),
    target_brightness=led_cfg["brightness"],
    dim_level=led_cfg["dim_level"],
)
led = LedRunner(
    syncer,
    led_manager,
    config["max_lamp_time_s"],
    shutoff_hour=schedule["shutoff_hour"],
    sync_hour=schedule["sync_hour"],
)


async def main():
    asyncio.create_task(status_led.run(wifi, syncer))
    asyncio.create_task(led.run())
    await asyncio.Event().wait()


asyncio.run(main())
