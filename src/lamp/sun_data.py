import errors
import ujson
import urequests

REQUEST_TIMEOUT_S = 10


class Coordinates:
    def __init__(self, longitude: float, latitude: float):
        self.longitude = "{:.2f}".format(longitude)
        self.latitude = "{:.2f}".format(latitude)

    def __str__(self) -> str:
        return f"lon: {self.longitude} lat: {self.latitude}"


class SunData:
    def __init__(self, sunrise: int, sunset: int):
        self.sunrise = sunrise
        self.sunset = sunset


class SunDataFetcher:
    def __init__(self, api_key: str, coords: Coordinates):
        self.api_key: str = api_key
        self.coords: Coordinates = coords

    def fetch_sun_data(self):
        """Returns SunData, or None on failure. Needs wifi to be up."""
        url = f"http://api.openweathermap.org/data/2.5/weather?appid={self.api_key}&units=metric&lat={self.coords.latitude}&lon={self.coords.longitude}"
        r = None
        try:
            print(f"[data] fetching sun data for {self.coords}")
            r = urequests.get(url, timeout=REQUEST_TIMEOUT_S)
            data = ujson.loads(r.text)
            sunrise = data["sys"]["sunrise"]
            sunset = data["sys"]["sunset"]
            print(f"[data] sunrise: {sunrise} sunset: {sunset}")
            return SunData(sunrise, sunset)
        except Exception as e:
            print("[data] error:", e)
            errors.record(f"sun data fetch failed: {e}")
            return None
        finally:
            if r is not None:
                r.close()
