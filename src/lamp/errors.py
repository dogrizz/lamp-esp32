import time

MAX_ERRORS = 50

_queue = []
_dropped = 0
_first = 0  # running index of _queue[0], so acks survive overflow mid-send


def date_str(datetime) -> str:
    y, m, d, h, mi, s, _, _ = datetime
    return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(y, m, d, h, mi, s)


def record(msg: str):
    """Queue an error for the next smaug report. Skipped until the clock is set."""
    global _dropped, _first
    now = time.localtime()
    if now[0] <= 2000:
        return
    _queue.append(f"{date_str(now)} {msg}")
    if len(_queue) > MAX_ERRORS:
        _queue.pop(0)
        _first += 1
        _dropped += 1


def pending():
    """Returns (errors, dropped, mark); pass dropped and mark to ack() once delivered."""
    return list(_queue), _dropped, _first + len(_queue)


def ack(dropped: int, mark: int):
    """Forget errors up to mark; anything recorded since stays queued."""
    global _dropped, _first
    count = mark - _first
    if count > 0:
        del _queue[:count]
        _first += count
    _dropped -= dropped
