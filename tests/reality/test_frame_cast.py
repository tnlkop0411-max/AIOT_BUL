"""화면 내보내기(frame_cast): 선 인식이 느려도 일정하게, 용접 중에는 멈추고, 닫기 전에 끝난다"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "arm-bridge"))
from frame_cast import FrameCast  # noqa: E402


def _cast(**k):
    sent = []
    c = FrameCast(lambda: "f", lambda f: b"jpg", lambda j: sent.append(time.monotonic()), period=0.02, log=lambda *a: None, **k)
    return c, sent


def test_sends_steadily_while_the_main_loop_is_busy():
    c, sent = _cast()
    c.start()
    time.sleep(0.5)  # 선 인식·팔 동작이 붙잡고 있는 동안
    c.stop()
    assert 10 <= len(sent) <= 27
    n = len(sent)
    time.sleep(0.1)
    assert len(sent) == n and not c.alive, "멈춘 뒤에는 카메라를 읽지 않는다"


def test_paused_while_welding_and_survives_errors():
    state = {"run": True, "err": True}

    def read():
        if state["err"]:
            state["err"] = False
            raise RuntimeError("카메라")
        return "f"

    sent = []
    c = FrameCast(read, lambda f: b"j", sent.append, paused=lambda: state["run"], period=0.01, log=lambda *a: None).start()
    time.sleep(0.1)
    assert not sent
    state["run"] = False
    time.sleep(0.15)
    c.stop()
    assert sent
