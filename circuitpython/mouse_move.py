import board
import digitalio
import time
import usb_hid
from adafruit_hid.mouse import Mouse

# 마우스 객체 생성 (abs=False 이므로 상대 이동)
mouse = Mouse(usb_hid.devices)

# 버튼 설정 (GP15 핀에 연결, 내부 풀업 사용)
button = digitalio.DigitalInOut(board.GP15)
button.direction = digitalio.Direction.INPUT
button.pull = digitalio.Pull.UP

while True:
    if not button.value:  # 버튼을 누를 때 (LOW)
        # 현재 마우스 위치에서 왼쪽으로 15 픽셀 이동 후 클릭
        # (x, y, wheel) -> x가 음수(-)이면 왼쪽으로 이동
        mouse.move(x=-15, y=0, wheel=0)
        mouse.click(Mouse.LEFT_BUTTON)
        
        # 연속으로 너무 빠르게 눌리는 것을 방지하기 위한 딜레이
        time.sleep(0.3)
        
    time.sleep(0.01)