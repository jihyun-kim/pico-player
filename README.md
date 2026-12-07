# pico-player

Pico 버튼/엔코더로 조작하는 웹 오디오 플레이어

- Pico(CircuitPython)가 USB 시리얼로 PLAY/REWIND/STOP/FWD/BACK 명령 전송
- Node 서버가 Pico 포트를 자동 탐색(PING 확인)해 Socket.IO로 브라우저에 전달
- 브라우저 포커스와 무관하게 재생 제어 (다른 앱 작업 중에도 동작)
