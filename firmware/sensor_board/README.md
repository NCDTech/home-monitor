# 센서 보드 프로그램

RP2040-Zero가 5초마다 한 줄씩 USB로 보냅니다.

```
{"t":22.91,"h":38.4,"lux":310,"co2":612}
```

`t`는 온도(°C), `h`는 습도(%), `lux`는 밝기(lx), `co2`는 이산화탄소(ppm)입니다. 대답이 없는 센서는 `null`로 나옵니다. 위 숫자는 꼴을 보여 주는 예입니다.

## 넣는 방법

[PlatformIO](https://platformio.org)가 있어야 합니다.

```
cd firmware/sensor_board
pio run -t upload
pio device monitor
```

처음 넣을 때 보드를 찾지 못하면, 보드의 BOOT 단추를 누른 채 USB를 꽂고 다시 합니다.

처음 빌드할 때는 도구와 라이브러리를 내려받느라 몇 분 걸립니다.

지금 상태: 빌드까지 확인했습니다. 실물 보드에서 확인한 뒤 v0.2로 올립니다.
