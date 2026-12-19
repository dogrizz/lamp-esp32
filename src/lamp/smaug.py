import errors
import ujson
import urequests

REQUEST_TIMEOUT_S = 10


class SmaugReporter:
    """Posts JSON payloads to the smaug collector."""

    def __init__(self, url: str, device_id: str):
        self.url = url
        self.device_id = device_id

    def send(self, payload: dict) -> bool:
        r = None
        try:
            r = urequests.post(
                self.url,
                data=ujson.dumps(payload),
                headers={
                    "Content-Type": "application/json",
                    "X-Device-ID": self.device_id,
                },
                timeout=REQUEST_TIMEOUT_S,
            )
            if r.status_code != 200:
                print(f"[smaug] rejected with {r.status_code}")
                errors.record(f"smaug rejected report with {r.status_code}")
                return False
            print("[smaug] report sent")
            return True
        except Exception as e:
            print("[smaug] error:", e)
            errors.record(f"smaug send failed: {e}")
            return False
        finally:
            if r is not None:
                r.close()
