import time

import errors
import ntptime


class TimeSync:
    def __init__(self):
        self.synced = False
        self.last_sync = None

    def sync_time(self) -> bool:
        """Sets RTC to UTC over NTP. Needs wifi to be up."""
        try:
            print("[time] syncing NTP...")
            ntptime.settime()
            self.synced = True
            self.last_sync = time.localtime()
            print("[time] synced:", self.last_sync)
            return True
        except Exception as e:
            print("[time] sync failed:", e)
            errors.record(f"ntp sync failed: {e}")
            return False
