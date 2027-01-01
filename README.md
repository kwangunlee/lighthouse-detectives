# 등대마을 탐정단 · 사라진 별빛

6세 안팎 어린이를 위한 3D 탐험 추리 게임입니다. 수달 탐정 보리가 부엉이 후후 박사, 거북이 콩이와 함께 바닷가 마을을 돌아다니며 네 조각으로 흩어진 별이를 찾습니다. 캐릭터, 마을, 이야기, 음악은 모두 이 게임을 위해 새로 만들었습니다.

- 게임: https://kwangunlee.github.io/lighthouse-detectives/
- 게임 모음: https://kwangunlee.github.io/game-platform/

## 이야기

| 순서 | 제목 | 풀어야 할 문제 |
| --- | --- | --- |
| 프리퀄 | 별이 떨어지던 밤 | 가로등을 켜고 등대까지 가기 |
| 1장 | 탐정단 모여라 | 친구 둘을 만나 탐정단 만들기 |
| 2장 | 뒤죽박죽 번호 깃발 | 단서 세 개로 누가 깃발을 섞었는지 찾기 |
| 3장 | 쿵쿵 동굴의 비밀 | 소리를 듣고 따라 치기 |
| 4장 | 시든 꽃밭 | 끊어진 물길 잇기 |
| 5장 | 안개 속 울음소리 | 별 조각을 맞추고 등대로 길 비추기 |
| 그 뒤 | 자유 놀이 | 조개 모으기, 모자 가게, 마을 구경 |

## 파일

- `index.html` 화면 모양, `engine.js` 그리기와 소리, `world.js` 섬과 캐릭터 움직임, `story.js` 이야기와 문제
- `chars.bin`, `props.bin`, `world.bin` 3D 모델과 지형
- `voice0.bin` ~ `voice6.bin` 미리 녹음한 대사(장별)
- `three.min.js` three.js r147 (MIT)
- `voice/` 대사 목록과 녹음 도구, `tools/` 모델과 검사에 쓴 스크립트(경로는 만들 때의 작업 폴더 기준)

서버나 빌드 없이 정적 호스팅에서 동작합니다. 진행 상황은 브라우저의 `lighthouse-detectives:v1`에 저장합니다.

## 목소리 바꾸기 (Gemini)

지금 대사 144줄은 무료 음성 엔진 Supertonic 3로 만들었습니다. Gemini 음성으로 다시 녹음하려면 다음 순서로 합니다.

1. 이 저장소의 Settings > Secrets and variables > Actions에서 `GOOGLE_API_KEY`를 등록합니다.
2. Actions > ‘목소리 녹음’ > Run workflow를 누릅니다. 일부 배역만 다시 만들려면 `bori,toto`처럼 적습니다.
3. 녹음이 끝나면 `voice0~6.bin`이 바뀌고 게임에 반영됩니다. 사용량 제한에 걸리면 거기까지만 저장하고, 다시 실행하면 이어서 녹음합니다. 한 배역의 대사가 모두 녹음된 뒤에 그 배역의 목소리가 바뀝니다.

열쇠는 코드나 게임 파일에 들어가지 않습니다. 배역별 목소리와 연기 지시는 `voice/make_voice.py`의 `CAST`에서 고칩니다.

배역 이름: `bori` 보리, `huhu` 후후 박사, `kong` 콩이, `toto` 토토, `mei` 메이 할머니, `dalsu` 달수 할아버지, `peli` 펠리 아저씨, `mole` 두리, `whale` 뭉게, `whaleM` 엄마 고래
