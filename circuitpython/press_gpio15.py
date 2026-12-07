import digitalio
import board
import time
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

kbd = Keyboard(usb_hid.devices)

# 버튼 설정 (내부 풀업 저항 활성화)
button = digitalio.DigitalInOut(board.GP15)
button.direction = digitalio.Direction.INPUT
button.pull = digitalio.Pull.UP

while True:
    if not button.value:  # 버튼이 눌렸을 때 (LOW)
        kbd.send(Keycode.SPACE)  # 스페이스바 입력 전송
        time.sleep(0.3)  # 중복 입력 방지 딜레이
    time.sleep(0.01)
      