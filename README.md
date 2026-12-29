# home-monitor

집 안의 온도, 습도, 밝기를 재서 하루 그래프로 보여 주는 작은 기기입니다. 센서 보드 하나를 PC에 꽂아 시작합니다. 값은 집 안의 PC에 쌓입니다.

*A small room monitor: temperature, humidity and light from one RP2040 board, drawn as a daily graph on your own PC. Try it without hardware using the mock sensor.*

![모의 센서로 연 화면](docs/screen.png)

## 바로 해 보기 (보드 없이)

Python 3.11 이상이면 됩니다. 따로 설치할 것이 없습니다.

```
git clone https://github.com/NCDTech/home-monitor
cd home-monitor
python -m home_monitor --demo
```

브라우저에서 `http://localhost:8000`을 열면 모의 센서 값이 움직입니다.

## 센서 보드로 재기

1. 부품을 준비하고 잇습니다. [부품과 조립](docs/build.md)
2. 보드에 프로그램을 넣습니다. [firmware/sensor_board](firmware/sensor_board/README.md)
3. PC에 USB로 꽂고 실행합니다.

```
pip install -r requirements.txt
python -m home_monitor
```

방 이름이나 포트를 바꾸려면 `config.example.toml`을 `config.toml`로 복사해서 고칩니다.

## 되는 것과 안 되는 것

| 기능 | 상태 |
|---|---|
| 모의 센서로 하루 그래프 보기 | v0.1 |
| 센서 보드를 PC에 꽂아 보기 | 프로그램은 들어 있습니다. 실물 확인 뒤 v0.2로 올립니다 |
| 이산화탄소 | 우리 시험 장치에서 값이 0으로 나와 확인하고 있습니다. 화면에는 아직 없습니다 |
| 휴대폰 알림 (시니어 안부 알리미) | 만드는 중입니다 |
| 약 복용 알리미, 기기 켜고 끄기 | 그다음입니다 |

## 알아 두실 것

- 공간의 상태를 보여 줍니다. 건강 상태를 진단하지 않습니다.
- 처음에는 이 PC에서만 화면이 열립니다. `config.toml`에서 `host`를 `"0.0.0.0"`으로 바꾸면 같은 집 안의 휴대폰에서도 열립니다. 로그인 기능이 없으니 집 밖에서 들어오게 열어 두지 마세요.
- 5V 저전압만 씁니다. 220V 배선은 다루지 않습니다.

## 폴더

| 자리 | 내용 |
|---|---|
| `home_monitor/` | 값을 읽고, 쌓고, 화면을 여는 프로그램 (Python) |
| `firmware/sensor_board/` | 온도, 습도, 밝기를 재는 보드 프로그램 (C++) |
| `docs/` | 부품 목록, 배선 그림, 조립 안내 |
| `tests/` | 자동 시험. `python -m unittest discover -s tests` |

## 참여하기

안 되는 점은 Issues에 적어 주세요. 고친 코드는 Pull request로 받습니다.

## 가져다 쓰기

```
출처: 앤씨디텍 (NCDTech) https://ncdtech.org
```

코드는 [MIT](LICENSE), 글과 그림은 [CC BY 4.0](LICENSE-docs)입니다. 출처를 적으면 수업과 유료 강의에도 쓸 수 있습니다. 앤씨디텍의 이름과 로고를 자기 제품 이름처럼 쓰는 것은 빼 주세요.

보드 프로그램은 [BH1750](https://github.com/claws/BH1750) (MIT)과 [SparkFun SCD4x](https://github.com/sparkfun/SparkFun_SCD4x_Arduino_Library) (MIT) 라이브러리를 내려받아 씁니다.

[홈페이지](https://ncdtech.org) / [교육](https://ncdtech.org/education/) / [YouTube](https://www.youtube.com/@NCDTech-Ai)
