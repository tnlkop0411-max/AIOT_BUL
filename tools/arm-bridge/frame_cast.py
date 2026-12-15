"""카메라 화면(arm/frame)을 선 인식·팔 동작과 따로 내보낸다.

예전에는 한 줄기에서 읽기 → 선 인식(젯슨에서 0.2초쯤) → 보내기를 차례로 했다. 그래서 쉬는 동안 초당 4장이었고,
구역을 보러 움직이는 동안(look)에는 한 장도 나가지 않아 화면이 멈춘 듯 보였다(2026-12-15 실물).
여기서는 뒤에서 가장 새 장만 골라 일정하게 보낸다. 늦으면 옛 장은 버린다(쌓지 않는다).
"""
import threading
import time


class FrameCast:
    """read() → 가장 새 장(없으면 None) · encode(frame) → jpg bytes(없으면 None) · send(jpg). paused()면 내보내지 않는다(용접 중에는 아크광을 입힌 영상이 따로 나간다)"""

    def __init__(self, read, encode, send, paused=lambda: False, period=0.125, log=print):
        self.read, self.encode, self.send, self.paused, self.period, self.log = read, encode, send, paused, period, log
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self._t.start()
        return self

    @property
    def alive(self):
        return self._t.is_alive() and not self._stop.is_set()

    def stop(self):
        """카메라를 닫기 전에 부른다: 읽는 중에 장치를 놓지 않게 끝난 뒤 돌아온다"""
        self._stop.set()
        if self._t.is_alive():
            self._t.join(timeout=2.0)

    def _loop(self):
        bad = 0
        while not self._stop.is_set():
            t0 = time.monotonic()
            try:
                if not self.paused():
                    f = self.read()
                    jpg = None if f is None or self._stop.is_set() or self.paused() else self.encode(f)
                    if jpg is not None:
                        self.send(jpg)
                bad = 0
            except Exception as e:  # noqa: BLE001  화면이 안 나가도 팔 동작은 막지 않는다
                bad += 1
                if bad in (1, 50):
                    self.log("카메라 화면 내보내기:", e)
            self._stop.wait(max(0.005, self.period - (time.monotonic() - t0)))
