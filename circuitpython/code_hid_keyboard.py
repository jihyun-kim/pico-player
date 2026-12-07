import board
import digitalio
import time
import rotaryio
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

# USB HID 키보드 초기화
kbd = Keyboard(usb_hid.devices)

# 1. 로터리 엔코더 설정 (GP10, GP11)
encoder = rotaryio.IncrementalEncoder(board.GP10, board.GP11)
last_position = encoder.position

# 2. 버튼 설정 함수 (코드 중복 방지 및 문법 오류 원천 차단)
def setup_button(pin):
    btn = digitalio.DigitalInOut(pin)
    btn.direction = digitalio.Direction.INPUT
    btn.pull = digitalio.Pull.UP
    return btn

# 3개의 버튼 생성 (각각 고유 핀 할당)
btn_play = setup_button(board.GP14)    # 재생/일시정지
btn_rewind = setup_button(board.GP15)  # 3초 뒤로가기
btn_stop = setup_button(board.GP16)    # 정지

print("Pico 컨트롤러 준비 완료 (버튼 및 엔코더 정상 작동)")

while True:
    # --- 로터리 엔코더 회전 감지 ---
    current_position = encoder.position
    if current_position != last_position:
        if current_position > last_position:
            # CW (시계 방향) -> 시간 증가 / 앞으로 가기
            kbd.send(Keycode.RIGHT_ARROW)
        else:
            # CCW (반시계 방향) -> 되감기 / 뒤로 가기
            kbd.send(Keycode.LEFT_ARROW)
        last_position = current_position

    # --- 버튼 입력 처리 ---
    if not btn_play.value:
        kbd.send(Keycode.SPACE)
        time.sleep(0.3)
        
    if not btn_rewind.value:
        kbd.send(Keycode.LEFT_ARROW)
        time.sleep(0.3)
        
    if not btn_stop.value:
        kbd.send(Keycode.ESCAPE)
        time.sleep(0.3)
        
    time.sleep(0.01)