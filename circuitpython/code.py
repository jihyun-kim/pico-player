import board
import digitalio
import rotaryio
import time
import usb_cdc

# 데이터용 USB 시리얼 (boot.py에서 활성화)
serial = usb_cdc.data
if serial is None:
    print("usb_cdc data 비활성: boot.py 확인 후 Pico를 다시 연결하세요")
else:
    serial.timeout = 0          # 읽기 논블로킹
    serial.write_timeout = 0.1


def send(cmd):
    """서버로 명령 한 줄 전송 (서버가 포트를 열지 않았으면 버림)"""
    print("send:", cmd)
    if serial is not None and serial.connected:
        try:
            serial.write((cmd + "\n").encode())
        except Exception as e:
            print("write 실패:", e)


class Button:
    """내부 풀업 버튼, 디바운스 포함 (누르는 순간 한 번만 True)"""

    def __init__(self, pin, cmd):
        self.io = digitalio.DigitalInOut(pin)
        self.io.switch_to_input(pull=digitalio.Pull.UP)
        self.cmd = cmd
        self.last = True
        self.changed = time.monotonic()

    def pressed(self):
        v = self.io.value
        now = time.monotonic()
        if v != self.last and now - self.changed > 0.03:
            self.last = v
            self.changed = now
            return not v  # LOW = 눌림
        return False


buttons = [
    Button(board.GP14, "PLAY"),    # 재생/일시정지
    Button(board.GP15, "REWIND"),  # 3초 뒤로
    Button(board.GP16, "STOP"),    # 정지
]

# 로터리 엔코더 (GP10, GP11)
encoder = rotaryio.IncrementalEncoder(board.GP10, board.GP11)
last_position = encoder.position

rx = b""

print("Pico 컨트롤러 준비 완료 (USB 시리얼 모드)")

while True:
    # --- 서버의 탐색 요청(PING)에 응답 ---
    if serial is not None and serial.in_waiting:
        rx += serial.read(serial.in_waiting)
        while True:
            i = rx.find(b"\n")
            if i < 0:
                break
            line = rx[:i].strip()
            rx = rx[i + 1:]
            if line == b"PING":
                serial.write(b"PICO-PLAYER\n")
        if len(rx) > 64:
            rx = b""

    # --- 로터리 엔코더 ---
    pos = encoder.position
    if pos != last_position:
        cmd = "FWD" if pos > last_position else "BACK"
        for _ in range(abs(pos - last_position)):
            send(cmd)
        last_position = pos

    # --- 버튼 ---
    for b in buttons:
        if b.pressed():
            send(b.cmd)

    time.sleep(0.005)
