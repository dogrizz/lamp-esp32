import errors
import uasyncio as asyncio
from smaug import SmaugReporter
from sun_data import SunData, SunDataFetcher
from time_sync import TimeSync
from wifi import WiFiManager

RETRY_DELAY_S = 60
MAX_ATTEMPTS = 10  # before falling back to the previous day's sun data
DAY_S = 24 * 3600


class Syncer:
    """Brings wifi up, syncs time, fetches sun data, reports to smaug, then drops wifi."""

    def __init__(
        self,
        wifi: WiFiManager,
        time_sync: TimeSync,
        sun_data_fetcher: SunDataFetcher,
        reporter: SmaugReporter,
        make_report,
    ):
        self.wifi = wifi
        self.time_sync = time_sync
        self.sun_data_fetcher = sun_data_fetcher
        self.reporter = reporter
        self.make_report = make_report  # (errors, dropped) -> dict, called after on_sun_data
        self.sun_data = None
        self.attempts = 0
        self.failed = False

    async def sync(self, on_sun_data):
        """Retries until sun data is known. Once a previous day's data exists,
        gives up after MAX_ATTEMPTS and reuses it shifted by a day."""
        self.attempts = 0
        while True:
            self.attempts += 1
            if await self._attempt(on_sun_data):
                self.failed = False
                return
            self.failed = True
            if self.sun_data is not None and self.attempts >= MAX_ATTEMPTS:
                prev = self.sun_data
                self.sun_data = SunData(prev.sunrise + DAY_S, prev.sunset + DAY_S)
                print("[sync] giving up, reusing previous sun data shifted by a day")
                errors.record(f"sync gave up after {self.attempts} attempts, reusing previous sun data")
                on_sun_data(self.sun_data)
                return
            print(f"[sync] attempt {self.attempts} failed, retrying in {RETRY_DELAY_S}s")
            errors.record(f"sync attempt {self.attempts} failed")
            await asyncio.sleep(RETRY_DELAY_S)

    async def _attempt(self, on_sun_data) -> bool:
        async with self.wifi as online:
            if not online:
                return False
            # a failed NTP sync is fine as long as the clock was set once
            if not self.time_sync.sync_time() and not self.time_sync.synced:
                return False
            sun_data = self.sun_data_fetcher.fetch_sun_data()
            if sun_data is None:
                return False
            self.sun_data = sun_data
            on_sun_data(sun_data)
            queued, dropped, mark = errors.pending()
            if self.reporter.send(self.make_report(queued, dropped)):
                errors.ack(dropped, mark)
            return True
