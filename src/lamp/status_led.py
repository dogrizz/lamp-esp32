import uasyncio as asyncio
from machine import Pin
from sync import Syncer
from wifi import WiFiManager


class StatusLED:
    def __init__(self, pin: int):
        self.led = Pin(pin, Pin.OUT)

    async def run(self, wifi: WiFiManager, syncer: Syncer):
        while True:
            if wifi.connected:
                self.led.on()  # solid ON = syncing
                await asyncio.sleep(1)
            elif syncer.failed:
                # blink = last sync failed, retrying
                self.led.on()
                await asyncio.sleep(0.2)
                self.led.off()
                await asyncio.sleep(0.8)
            else:
                self.led.off()  # OFF = idle, radio off
                await asyncio.sleep(1)
