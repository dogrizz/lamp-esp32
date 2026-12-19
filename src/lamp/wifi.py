import errors
import network
import uasyncio as asyncio

CONNECT_TIMEOUT_S = 15


class WiFiManager:
    """Keeps the radio off except inside `async with wifi as online:` blocks."""

    def __init__(self, ssid: str, password: str):
        self.ssid: str = ssid
        self.password: str = password
        self.wlan = network.WLAN(network.STA_IF)
        self.connected: bool = False

    async def connect(self) -> bool:
        try:
            self.wlan.active(True)
            if not self.wlan.isconnected():
                print("[wifi] connecting...")
                self.wlan.connect(self.ssid, self.password)
                for _ in range(CONNECT_TIMEOUT_S * 2):
                    if self.wlan.isconnected():
                        break
                    await asyncio.sleep(0.5)
            self.connected = self.wlan.isconnected()
            if self.connected:
                print("[wifi] connected:", self.wlan.ifconfig())
            else:
                print(f"[wifi] connect failed (status {self.wlan.status()})")
                errors.record(f"wifi connect failed (status {self.wlan.status()})")
        except OSError as e:
            self.connected = False
            print("[wifi] error:", e)
            errors.record(f"wifi error: {e}")
        return self.connected

    def disconnect(self):
        try:
            self.wlan.disconnect()
            self.wlan.active(False)
        except OSError as e:
            print("[wifi] error while disconnecting:", e)
            errors.record(f"wifi error while disconnecting: {e}")
        self.connected = False
        print("[wifi] off")

    async def __aenter__(self) -> bool:
        return await self.connect()

    async def __aexit__(self, *exc):
        self.disconnect()
