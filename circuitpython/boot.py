# boot.py: 보드 전원이 들어올 때(리셋 시) 한 번 실행됩니다.
# 콘솔(REPL)용 시리얼과 별도로 "데이터용 USB 시리얼"을 켭니다.
# 주의: 이 파일을 수정한 뒤에는 Pico를 USB에서 뽑았다 다시 꽂아야 적용됩니다.
import usb_cdc

usb_cdc.enable(console=True, data=True)
