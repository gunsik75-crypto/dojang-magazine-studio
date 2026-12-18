# 배포 방법

이 앱은 정적 파일(HTML/CSS/JS) 몇 개 + 샘플 이미지 하나입니다. 서버·빌드·로그인이 필요 없습니다.
코드 확인만 구글 Apps Script 웹앱(체험 코드 서버)을 씁니다.

## 지금 상태 (2026-12-17) — 정식판 잠금 + 4일 체험판(기기 2대) 공개

| 주소 | 파일 | 무엇인가 |
| --- | --- | --- |
| https://gunsik75-crypto.github.io/dojang-magazine-studio/ | `index.html` | **정식판 잠금 페이지** — 열면 곧바로 `trial.html`(코드 게이트)로 넘깁니다 |
| https://gunsik75-crypto.github.io/dojang-magazine-studio/trial.html | `trial.html` + `trial-config.js` | 4일 체험판 — **코드 하나 = 기기 2대(PC·폰)** · 첫 사용부터 4일 |
| https://gunsik75-crypto.github.io/dojang-magazine-studio/demo.html | `demo.html` | 워터마크 데모(표지 2종만) — 그대로 유지 |

- 정식판 원본 소스는 **저장소 밖** `projects/dojang-magazine-studio-private/index.html` 에 있습니다.
  공개 저장소에 넣으면 누구나 주소로 받아 갈 수 있어서 일부러 뺐습니다.
- 공개 저장소 **`gunsik75-crypto/dojang-magazine-studio`** · GitHub Pages (`Deploy from a branch` · `main` · `/ (root)` · HTTPS).
- `main`에 푸시하면 1~2분 뒤 자동 배포됩니다. 워크플로 파일·추가 설정은 필요 없습니다.

### 2026-12-17 업그레이드 (정식판·체험판 동시 반영)

- **✨ 인물 콕 찍기**: MediaPipe `InteractiveSegmenter`(magic_touch) — 여러 명 사진에서 누른 아이 1명만 컬러.
- **👥 인물 전체**: `ImageSegmenter` — 1순위 가벼운 `selfie_segmenter`(float16, 약 250KB), 실패하면 대체 `selfie_multiclass_256x256`(약 16MB). 모델별 GPU → CPU 자동 폴백 · 모델 직접 내려받기(25초 타임아웃) · 분석 결과 20초 타임아웃 · 사진은 긴 변 1024px로 줄여 분석(폰 원본 대용량 사진 대비). 실패하면 상태 문구에 `원인: AI.lastErr` 요약이 보입니다. (2026-12-17 수정 — 검증: `downloads/매거진-스튜디오-업그레이드-검증/ai-all-fix.png`)
- **배경 그라데이션 자유 조절**: 모양 7종 × 색 7종(직접 고르기 포함) × 세기 0~100%. 템플릿을 바꿔도 유지, `템플릿 기본값`으로 복귀.
- **✍️ 글자 이동**: 제목·인용구 블록을 캔버스에서 직접 드래그(점선 테두리는 미리보기 전용, PNG에는 미포함) + 좌우/위아래 슬라이더.
  이동 범위는 **좌우 ±900 · 위아래 ±1000** — 캔버스 왼쪽·오른쪽·위·아래 끝까지 옮길 수 있습니다(6종 템플릿 전부 확인).
  검증: `downloads/매거진-스튜디오-업그레이드-검증/text-bottom-fix.png`
- **내 폰트**: .ttf/.otf/.woff2 업로드 → `FontFace`로 즉시 적용(제목·부제·인구), localStorage에 보관(2MB 이하).
- **6종 템플릿 디자인 업그레이드**: 헤더(도장명 × 날짜 — 얇은 선 — VOL), 하단 저작권 문구, 원본 표지 6장에 가깝게 재배치.
- **빌드**: 정식판 원본을 고친 뒤 `python3 tools/sync_trial.py` → `python3 build_trial.py` → `python3 build.py`.
- **AI 인물 전체 수정(2026-12-17)**: 관장님 제보 "인물전체를 누르니까 AI를 쓸 수 없다고 하네" → 16MB 모델 단일 의존·6초 타임아웃을 위 구성(250KB 모델 우선 + 대체 모델, 20초 타임아웃, GPU→CPU, 리사이즈 입력)으로 바꿈.

### 2026-12-17 두 번째 수정 — AI 라이브러리 다중 CDN · 제목 크기 · 글씨 색 범위

- **AI 라이브러리 CDN 폴백**: 관장님 스크린샷의 `원인: Failed to fetch dynamically imported module: https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/vision_bundle.mjs` 대응.
  `AI_VISION_BASES` = `cdn.jsdelivr.net` → `unpkg.com` → `fastly.jsdelivr.net`. 각 주소에서 `vision_bundle.mjs` import(막히면 `fetch→Blob→import`) + `/wasm/vision_wasm_internal.js` 응답 확인 + `FilesetResolver.forVisionTasks(base + '/wasm')` 까지 통과한 주소를 `AI.visionBase` 에 기억해 세그먼터 생성에 그대로 사용. 세 곳 모두 실패하면 상태 문구에 `원인:` 과 함께 세 주소의 실패 이유가 나옵니다.
  모델 파일도 여러 주소 시도: `selfie_multiclass_256x256` 은 구글 저장소 → HuggingFace `litert-community/MediaPipe-Selfie-Segmentation`(같은 파일임을 앞 1MB 해시로 확인). `magic_touch` 는 HuggingFace `.task` 가 int8 묶음이라 MediaPipe 0.10.14 에서 `INVALID_ARGUMENT: The model is not a valid Flatbuffer` 로 실패해 **넣지 않았습니다**(검증된 주소만 사용).
- **제목 글씨 크기**: `06 문구` → `제목 글씨 크기` 슬라이더(60~160%). `autoSize()` 가 100% 기준 크기를 먼저 재고 배율만큼 다시 맞추며, 커질 때는 제목 위쪽 기준을 고정하고 아래로 자라게 해 헤더를 덮지 않습니다. 6종 템플릿 전부 확인.
- **글씨 색 범위**: `06 문구` → `색을 바꿀 글씨` 칩 `전체 글씨` / `제목만`. `전체 글씨`면 인용구·부제·본문·헤더·하단 문구·저작권까지 같은 색으로 바뀌고(밝은 글씨엔 어두운 후광 자동), `제목만`이면 예전처럼 제목만 바뀝니다.
- **검증(Playwright)**: `downloads/매거진-스튜디오-업그레이드-검증/` — `ai-cdn-fallback.png`(jsdelivr 완전 차단 → unpkg 로 👥 인물 전체 + ✨ 인물 콕 2명), `ai-cdn-fallback-fastly.png`(jsdelivr·unpkg 차단 → fastly), `ai-cdn-allblocked.png`(세 곳 모두 차단 시 원인 표시), `ai-model-hf-fallback.png`(구글 저장소 차단 → HuggingFace multiclass), `text-title-size-100.png` / `text-title-size-160.png` / `text-courage-size-160.png`, `text-color-all.png` / `text-color-title-only.png`.
- **라이브 확인(6cb3046)**: `trial.html` 코드 게이트 통과 후 `cdn.jsdelivr.net` 완전 차단 상태에서 👥 인물 전체 2.5초(및 unpkg 사용) · ✨ 인물 콕 2명 성공, 제목 크기 100→160% 반영(`ai-cdn-fallback-live.png` · `live-title-size-color.png`).

### 2026-12-17 세 번째 수정 — AI 라이브러리 자체 호스팅(외부 CDN 의존 제거)

- **증상**: 관장님 캡처 `원인: AI 라이브러리를 받지 못했어요 (cdn.jsdelivr.net: Failed to fetch dynamically imported module: https…` — 세 CDN(jsdelivr·unpkg·fastly)이 모두 막히는 네트워크/보안 환경.
- **해결**: 라이브러리·wasm·모델을 저장소 안에 직접 넣고 **같은 주소(동일 출처)** 에서 받습니다.
  - `assets/ai/vision_bundle.mjs`, `assets/ai/wasm/vision_wasm_internal.js|.wasm`, `assets/ai/wasm/vision_wasm_nosimd_internal.js|.wasm` (= npm `@mediapipe/tasks-vision@0.10.14` 사본, 합계 약 19MB)
  - `assets/ai/selfie_segmenter.tflite`(250KB) · `assets/ai/magic_touch.tflite`(6.2MB) — 출처·해시는 `assets/ai/NOTICE.md`
  - `AI_VISION_BASES` 1순위 `./assets/ai` → 2순위 `https://gunsik75-crypto.github.io/dojang-magazine-studio/assets/ai` → 3~5순위 기존 CDN. `file://`(단일 파일판)일 때는 `./assets/ai` 를 건너뜁니다.
  - 모델 주소도 `assets/ai/…` → GitHub Pages 사본 → 구글 저장소 순. `magic_touch` 도 자체 호스팅이라 **인물 콕 찍기**가 외부 차단 상태에서 그대로 동작합니다.
  - `build.py`·`build_trial.py` 는 단일 파일 HTML 안에 `vision_bundle.mjs` 를 base64(`AI_BUNDLE_B64`)로 품어, 주소가 전부 막혀도 마지막 수단으로 Blob import 하게 했습니다.
  - 웹앱 ZIP(`downloads/도장매거진-스튜디오-웹앱.zip`)에 `assets/ai/` 를 함께 넣어 압축을 풀기만 하면 외부 CDN 없이 동작합니다(12MB).
- **검증(Playwright, `cdn.jsdelivr.net`·`unpkg`·`fastly`·`storage.googleapis.com`·`huggingface.co`·`script.google.com` 전부 차단)**
  - 로컬 http(저장소 폴더) `trial.html` → 👥 인물 전체 1.7초(`visionBase: ./assets/ai`, `selfie/GPU`) · ✨ 인물 콕 찍기 2명 성공 → `ai-selfhosted.png` · `ai-selfhosted-pin.png`
  - 라이브 `https://gunsik75-crypto.github.io/dojang-magazine-studio/trial.html` → 👥 인물 전체 2.2초 · ✨ 인물 콕 2명 성공, 요청은 전부 `gunsik75-crypto.github.io/dojang-magazine-studio/assets/ai/…` → `ai-selfhosted-live.png` · `ai-selfhosted-live-pin.png`
  - 라이브 · 폰 화면(390×844 터치) → 👥 2.7초 · ✨ 콕 1명 5.0초(6.2MB magic_touch 첫 내려받기 포함) 성공 → `ai-selfhosted-live-mobile.png` · `ai-selfhosted-live-mobile-pin.png`
  - 단일 파일(`file://` `downloads/도장-매거진-스튜디오-체험판.html`, 번들 내장 + GitHub Pages wasm) → 👥 2.7초 · ✨ 2명 성공 → `ai-selfhosted-singlefile.png`
  - 웹앱 ZIP 풀어서 로컬 http → 👥 1.9초 · ✨ 2명 성공, 요청은 `assets/ai` 뿐 → `ai-selfhosted-webapp-zip.png`
- 참고: 같은 이유로 `cdn.jsdelivr.net` 에서 받던 **Pretendard 글꼴 CSS** 도 막혀 시스템 글꼴로 보입니다(기능·AI와 무관, 다음에 자체 호스팅 검토).

### 2026-12-17 네 번째 수정 — 문구 겹침·로고 가림·예전 저장값의 어두운 띠 (6c1be05)

증상(관장님 캡처·렌더 확인): ①아래쪽 `본문`·`인용구`·`하단문구`·`저작권`이 서로 겹치고 ②우하단 다온 원형 로고가 `인용구`를 덮고 ③업그레이드 전에 저장한 사용자는 아래쪽 어두운 띠가 사라져 밝은 사진 위에서 금색·흰 글씨가 읽히지 않음.

- `logoBottomTop()` · `bottomClear()` 도우미 추가 — 아래쪽(좌하단·우하단)에 로고가 있으면 글자가 로고 위에서 끝난다.
- **CHALLENGE**: 인용구 줄을 먼저 계산해 `qBottom = bottomClear(1156)` 으로 올리고, 금색 밑줄도 그 위로(`qRuleY`). 본문은 인용구 위에서 끝나게(`bLast = min(872+…, qTop-26)`).
- **SPORTS**: 아래쪽 로고가 있으면 인용구·본문 기둥을 통째로 위로(`top = 762`).
- **GROWTH·COURAGE·FOCUS·SPORTS·PASSION**: 제목 아래 부제 간격 +28~34px, COURAGE 본문도 부제 아래로(+32px).
- **예전 저장값 호환**: 저장값에 `frame` 키가 없으면 `{pos:'both', tone:'navy', strength:86}` 로 되살린다(`loadSettings` 의 `LEGACY_FRAME`). 업그레이드 전 표지와 같은 위·아래 띠.
- 검증(Playwright, 문구 상자 HIT 로 숫자 확인): 6종 템플릿에서 실제 글자끼리 겹치는 곳 0 — 남은 상자 겹침은 드래그용 여백(HIT_PAD 14)이다. 다온 저장값 그대로 렌더 → `downloads/다온매거진-미니앱-검증/3-수정후-화면.png`, 템플릿별 → `4-수정후-챌린지(기본사진).png` · `5-수정후-스포츠.png`.
- 반영처: 정식판 원본 → `trial.html`(sync_trial) → `downloads/도장-매거진-스튜디오.html` · `…-체험판.html` · `…-웹앱.zip` · 피클 미니앱 `다온 매거진 스튜디오`.

### 4일 체험판

- 파일: `trial.html` + `trial-config.js` (+ 단일 파일판용 `build_trial.py`)
- 코드 확인 서버(구글 Apps Script 웹앱) — **배포 완료**:
  `https://script.google.com/macros/s/AKfycbznN82ox-I5Aig7R_8Kky7nXN_21BMo2PcDP3oefsUZ10Y6JZVsQIh5bnzQq0LVKgIwNQ/exec`
  (프로젝트 이름 `도장매거진 체험코드 서버` · 실행: 나 · 액세스: 모든 사용자)
- 운영 규칙: 코드 하나 = **기기 2대(PC·폰)**. 1번째 기기에서 4일이 시작되고, 2번째 기기도 **같은 만료 시각**. 3번째 기기는 `already_used`.
- 체험 코드 20개 + 운영 안내: `downloads/매거진-스튜디오-체험판-운영/`
  (**공개 저장소에 올리지 마세요** — `앱스스크립트-도장매거진-체험코드.gs`, `체험코드-목록.md/.csv`)

### Apps Script 서버를 고쳤을 때 (재배포)

1. https://script.google.com → **도장매거진 체험코드 서버** 열기
2. `downloads/매거진-스튜디오-체험판-운영/앱스스크립트-도장매거진-체험코드.gs` 내용을 통째로 붙여넣기 → 저장(Ctrl+S)
3. **배포 → 배포 관리 → 연필(편집) → 버전: 새 버전 → 배포** — 이렇게 해야 **웹앱 주소가 그대로** 유지됩니다.
   (`새 배포`를 누르면 주소가 바뀌어 `trial-config.js`도 같이 고쳐야 합니다)

## 확인 명령

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://gunsik75-crypto.github.io/dojang-magazine-studio/
curl -s -o /dev/null -w "%{http_code}\n" https://gunsik75-crypto.github.io/dojang-magazine-studio/trial.html
curl -s -o /dev/null -w "%{http_code}\n" https://gunsik75-crypto.github.io/dojang-magazine-studio/trial-config.js
curl -s "https://script.google.com/macros/s/AKfycbznN82ox-I5Aig7R_8Kky7nXN_21BMo2PcDP3oefsUZ10Y6JZVsQIh5bnzQq0LVKgIwNQ/exec?action=ping"
```

`200` 이고 `{"ok":true,...}` 이면 정상입니다.

## 푸시하는 방법 (다음에 고쳤을 때)

```bash
cd projects/dojang-magazine-studio
git add -A
git commit -m "표지 템플릿 수정"
git push
```

`origin`은 이미 `https://github.com/gunsik75-crypto/dojang-magazine-studio.git` 로 연결되어 있습니다.

## 배포용 파일 다시 만들기

```bash
cd projects/dojang-magazine-studio
python3 build.py          # 정식판(비공개 원본) → downloads/도장-매거진-스튜디오.html + 웹앱 zip
python3 build_demo.py     # 데모 → downloads/도장-매거진-스튜디오-데모.html
python3 build_trial.py    # 체험판 → downloads/도장-매거진-스튜디오-체험판.html
```

- `build.py` 는 공개 저장소의 `index.html`(잠금 페이지)이 아니라
  **`projects/dojang-magazine-studio-private/index.html`** 을 원본으로 씁니다.
- `downloads/도장-매거진-스튜디오.html` — 샘플 사진을 품은 정식판 단일 파일(판매·전달용, 공개하지 마세요)
- `downloads/도장매거진-스튜디오-웹앱.zip` — 정식판 소스 묶음(구매자 전달용)
- `downloads/도장-매거진-스튜디오-체험판.html` — 체험판 단일 파일(설정·샘플 사진 인라인, 더블클릭으로 열림)

## 판매용으로 배포할 때 체크

- 앱 코드에는 도장별 데이터가 들어 있지 않습니다. 각 관장님이 자기 브라우저에서 이름·로고·사진을 넣습니다(`localStorage`).
- 올린 사진은 서버로 가지 않습니다. AI 모델과 폰트만 CDN에서 받습니다.
- 정식판을 건네는 방법: `downloads/도장-매거진-스튜디오.html` 파일을 카톡·메일로 보내거나,
  구매자 전용 주소를 따로 만들어 올립니다(공개 저장소의 `/`는 잠겨 있습니다).
- 도메인을 붙이면 `CNAME` 파일을 저장소 루트에 추가하면 됩니다.

## 2026-12-17 라이브 확인

- 문구 7덩어리 분리(상단·배지·제목·부제·인용구·본문·하단) · 문구별 크기(50~200%)·색 → `trial.html` 반영, 라이브
  `https://gunsik75-crypto.github.io/dojang-magazine-studio/trial.html` 에서 7개 덩어리 각각 따로 끌리고
  문구별 크기·색이 적용되는 것 확인(체험 게이트 뒤에서 `MAGAZINE.textPart` 로 확인).
- 기본 샘플 사진을 **범용 태권도 수련 사진**(AI 생성 · 1080×1350 · 간판·로고·글자 없음)으로 교체 —
  처음 여는 관장님이 다른 도장(다온태권도) 사진을 보지 않습니다. `assets/sample-dojang.jpg` 한 파일만 바꾸면
  `trial.html`·`demo.html`·단일 파일판이 함께 바뀝니다(`build.py`·`build_trial.py` 가 base64로 인라인).

### 2026-12-17 네 번째 수정 — 피클 앱 미리보기(pickle://) 대응 · 버튼 잠김 제거

관장님 제보: 채팅에 올린 `도장-매거진-스튜디오.html` 을 눌러 **피클 앱 안 미리보기(`pickle://…`)** 로 열었더니
`원인: AI 라이브러리를 받지 못했어요 (앱 내부 사본(assets/ai): Failed to fetch dynamically imported module: pic…)`
가 뜨고, 그다음에는 `인물 전체` 버튼이 **눌러지지도 않았습니다**.

원인 두 가지

1. 예전 코드는 `location.protocol !== 'file:'` 일 때만 같은 주소 사본을 건너뛰었기 때문에, `pickle:` 에서도
   `./assets/ai`(상대 주소 → `pickle://…/assets/ai`)를 첫 순서로 시도했습니다. 그 주소는 없거나 브라우저가
   모듈 `import()` 를 막아 바로 실패합니다.
2. 실패한 시도가 주소 5곳 × (엔진 20초 + wasm 12초 + 준비 15초) 로 늘어져 **3~5분 동안 `AI.busy = true`** 로
   남았고, 그동안 두 AI 버튼이 `disabled` 라 "눌러지지 않는" 것처럼 보였습니다.

고친 것

- **`import()` 없는 엔진 사본 추가** — `tools/make_iife.py` 가 `vision_bundle.mjs` 의 마지막 `export{…}` 한 줄을
  `window.__MP_VISION__ = {…}` 로 바꿔 **`assets/ai/vision_bundle.iife.js`** 를 만듭니다(저장소에 함께 올림, 자동 생성 파일).
  앱은 ① `<script src=…/vision_bundle.iife.js>` → ② `fetch` 로 받아 그 자리에서 실행 → ③ 예전 `import()` 순으로 시도합니다.
- **출처 판별** — `aiIsWebOrigin()` 로 `http:`·`https:` 인지 확인하고, 아닌 곳(`pickle:`·`file:`·`about:`)에서는
  `./assets/ai` 를 **아예 건너뛰고** GitHub Pages 사본(`AI_SELF_HOST_REMOTE`)부터 씁니다. 모델 주소도 같습니다.
- **파일 안에 품는 엔진 교체** — `build.py`·`build_trial.py` 가 `.mjs` 대신 `.iife.js` 를 단일 파일에 넣고,
  꺼낼 때 `import(blob)` 대신 그 자리에서 실행합니다(`TextDecoder` → `eval`). pickle://·file:// 에서도 됩니다.
- **시간예산·진행 표시** — 주소마다 엔진·wasm 단계를 8~12초로 줄이고, 전체 50초(http(s)는 90초)를 넘기면 남은 주소를
  건너뜁니다. 상태줄에 `AI 엔진을 준비하고 있어요 (2/5) · unpkg.com` 처럼 지금 몇 번째인지 보입니다.
- **버튼 잠김 안전장치** — `aiWatchStart()` 가 180초 안전장치로 `AI.busy` 와 두 버튼을 무조건 풉니다(`AI_WATCH`).
  분석 중에 버튼을 다시 누르면 `AI가 아직 분석 중이에요 · 잠시만 기다려 주세요` 토스트로 알려 줍니다.
- **안내 문구** — 실패하면 상태줄 끝에 `· 앱 미리보기(pickle://)에서는 AI가 막힐 수 있어요 · 크롬/엣지 브라우저로 열면
  바로 됩니다` (`aiPlaceHint()`). `file:`·`about:` 에서는 그에 맞는 문구.

검증 (Playwright · headless Chromium · 외부 CDN 7곳 전부 차단)

| 상황 | 결과 | 시간 |
| --- | --- | --- |
| 로컬 http `trial.html` | 👥 인물 전체 성공(인물 1명, 마스크 21.8%) · ✨ 콕 2명 · `visionBase=./assets/ai` (iife `<script>`) | 3.5초 |
| 단일 파일 `file://` | 성공 · `visionBase=GitHub Pages 사본` (iife → 없으면 mjs 폴백) | 4.5초 |
| `about:srcdoc` iframe (= picke:// 흉내) | 성공 · `protocol=about:` 인데도 원격 iife 로 동작 | 4.4초 |
| 위 상황 + 깃허브까지 전부 차단 | 1.8초 만에 실패 · **버튼 잠김 없음** · 안내 문구 표시 · `AI.busy=false` | 1.8초 |

- 스크린샷: `downloads/매거진-스튜디오-업그레이드-검증/pickle-local-all.png`·`pickle-single-all.png`·`pickle-srcdoc-all.png`
- 테스트 스크립트: `tmp/selfhost/test_pickle.py` (소스만 임시 폴더, 저장소에는 넣지 않음)
- 빌드: `python3 tools/sync_trial.py` → `python3 build_trial.py` → `python3 build.py` (모두 `vision_bundle.iife.js` 를 품음)

- **추가 수정(같은 날) — wasm 준비 확인의 `Range` 요청이 캐시를 오염**: `aiCheckWasm` 이 `Range: bytes=0-1023` 로
  앞 1KB만 받았는데 GitHub Pages 가 `206` 으로 답하고, 브라우저가 그 잘린 응답을 캐시해 이어지는 MediaPipe 의
  `<script>` 로더가 `Unexpected end of input` → `ModuleFactory not set.` 으로 실패했습니다(단일 파일 `file://`·비-http 출처에서
  재현 · 푸시 직후 발생). 지금은 `cache:'no-store'` 로 Range 없이 응답 코드만 보고 본문은 즉시 취소합니다.
  재검증: `file://` 단일 파일 3.7초 · `about:srcdoc`(비-http) 3.5초 · 체험판 단일 파일(폰 화면) 2.0초 모두 👥 인물 전체 성공 · pageerror 없음
  · 라이브(PC·폰) 3.3~3.9초 성공(`pickle-live-pc.png` · `pickle-live-mobile.png`).

남은 한계

- 네트워크가 아예 없는 상태에서는 엔진은 파일 안에서 꺼내지만 **wasm(약 2.5MB)·모델 파일**은 원격에서 받아야 해
  `인물 전체/콕` 이 실패합니다(안내 문구 + 버튼 잠김 없음). wasm·모델까지 품으려면 단일 파일이 4MB 이상이 되어 넣지 않았습니다.
- `pickle:` 스킴의 실제 앱 안에서는 이 환경에서 직접 열 수 없어, 같은 조건(비-http 출처 + 불투명 origin)인
  `about:srcdoc`·`file://` 로 대신 확인했습니다. 실제 피클 미리보기에서도 `<script src>`·`fetch` 가 막히면
  파일에 품은 엔진으로 넘어가고, wasm 만 원격이므로 실패하더라도 안내 문구와 함께 1~2초 안에 멈춥니다.

### 2026-12-17 다섯 번째 수정 — 문구 가독성 + 가로 폭 조절 (1ccee9a)

관장님 제보: "본문설명과 하단 문구 글씨가 잘 보이지 않는 문제 / 글씨크기시 좌우넓히기가 되면 좋겠어"

- **가독성**
  - `INK` 기본 알파 상향: soft 0.82/0.84→**0.90/0.92**, mid 0.66/0.70→**0.78/0.82**, faint 0.48/0.56→**0.62/0.68**.
  - `본문 설명(body)`은 6종 템플릿 모두 `INK.soft()`(진한 잉크)로 통일, `하단 문구(footer)`는 챌린지 `INK.faint()`→`INK.soft()`, `저작권 문구`는 `INK.mid()`.
  - `haloOn()`을 강화 — 밝은 글씨엔 어두운 후광(blur 10 · alpha .8), 어두운 글씨엔 흰 후광(blur 11 · alpha .96) + **글자 뒤에 얇은 외곽선 한 겹**(`drawSpaced()`·`fillTextHalo()`, 굵기 = 글씨 크기 × 0.15, 2.4~5.5px). `beginText()`마다 `ctx._halo`를 초기화하고, `titleShadowOn()`·`shadowOff()`는 외곽선을 끕니다.
  - 인용구·부제·성장/스포츠 하단 문구에도 `haloOn()` 추가. 집중 템플릿 부제·스포츠 템플릿 부제는 `wrapLines()`로 줄바꿈하도록 바꿈(가로 폭 적용).
  - `06 문구 → 문구 꾸미기`에 **`🖋 글씨 그림자 · 외곽선 (가독성)`** 칩(기본 켜짐, `state.textHalo`로 저장 · `settingsSnapshot().textHalo`).
- **가로 폭(좌우 넓히기)**
  - `textStyles[part].width` 추가(기본 100 = 기존 비율 유지, 범위 **40~300%**, step 5). `pwidth(part, base) = min(base × max(1, partK) × widthK, W−144)`, `autoSize()`는 `maxW × widthK`.
  - 적용 곳: 제목·배지(`autoSize`), 부제·인용구·본문(`wrapLines`), 상단 헤더(`maxW = min(pwidth('header',610), W−260)`), 하단 문구(`footerLine` · 성장/스포츠 자체 footer) — 히트박스는 실제 그린 줄의 측정 폭(`markLines`)이라 넓어진 폭에 그대로 따라감.
  - UI: `06 문구 → 문구 꾸미기` 크기 슬라이더 아래 **`가로 폭` 슬라이더** + 안내문. `syncTextStyleUI()`·`setPartWidth()`·`partReset`(폭도 100%로 초기화) · `MAGAZINE.textPart(part, {width})`.
  - 저장: 옛 저장값(width 없음)은 100으로 읽음. `textHalo` 없으면 기본 켜짐.
- **검증(Playwright, 라이브 `daon-pro-j3qt85vzvkj8.html` · 커밋 1ccee9a)**
  - HTTP 200 · 콘솔 오류 0 · 실패 요청 0 · `partWidth` 존재 · `haloChip aria-pressed=true`.
  - 기본 상태(체험판 샘플 사진): 본문·하단·저작권 또렷(흰 도복·남색 띠 위) `before→after` 비교 `downloads/매거진-스튜디오-업그레이드-검증/text-width-readability-live.png`.
  - 가로 폭 100→300%: 인용구 히트박스 도전 372→564 · 성장 400→746 · 용기 653→816 · 집중 518→724 · 스포츠 357→634 · 열정 336→583, 본문 349→390(도전)·368→468(집중)·370→414(스포츠). 긴 본문으로 확인: 폭 40/100/200/300% → 히트박스 167/372/677/972px(3줄→2줄→1줄).
  - 체험판 `trial.html`(코드 게이트 정상) · 단일 파일 `downloads/도장-매거진-스튜디오.html`(file://) · `downloads/도장-매거진-스튜디오-체험판.html` 재생성 — 같은 기능 포함, 오류 0.

### 2026-12-17 여섯 번째 수정 — 도장 로고를 마우스·터치로 끌어 옮기기 (7032ae7)

관장님 요청: "매거진 스튜디오 로고도 마우스로 움직일수 있게해줘"

- **로고 드래그 이동**: 상단 **✍️ 글자·로고**(옛 `글자 이동`) 모드에서 **원형 마크 · 가로형 상호 · 직접 올린 로고**를 캔버스 어디로든 마우스·손가락으로 끌어 옮깁니다.
  - `state.logoX · logoY`(오프셋 px, 기본 0) 추가 — `logoBaseBox()`(모서리 기본 자리) + `logoOffset()` = `logoBox()`(실제 그리는 자리). **오프셋 0이면 예전과 완전히 같은 자리**라 예전 저장값과 하위 호환.
  - 히트박스 `LOGO_HIT`(= `logoHitBox()`)는 그려진 영역 그대로 — 원형은 흰 원 반지름, 가로형은 흰 판 + 여백 16px. 로고가 문구 위에 겹치면 **로고가 먼저 잡히고**, 문구만 있는 곳을 누르면 그 문구가 잡힙니다.
  - 점선 테두리 + 금색 `로고` 라벨은 미리보기 전용(PNG에는 안 들어감). 잡으면 이동 퀵 바가 "잡은 문구 → 로고"로 바뀌고 글씨 크기 슬라이더 대신 안내문이 나옵니다(좌우·위아래 슬라이더는 로고 오프셋을 ±1000/±1100으로 조절).
  - `로고 위치 초기화` — **07 로고 패널**과 **이동 퀵 바** 두 곳. 모서리(자동/좌상·우상·좌하·우하)를 다시 고르면 끌어 둔 오프셋은 0으로 풀립니다.
  - 문구 배치(`logoBottomTop()`)는 **모서리 기본 자리**로 계산 — 로고를 끌어 옮겨도 본문·인용구가 출렁이지 않습니다.
  - 저장: `settingsSnapshot().logoX/logoY` · `loadSettings()`에서 클램프해 복원(새로고침·PNG 저장에도 그 자리 그대로).
- **검증(Playwright, 라이브 `daon-pro-j3qt85vzvkj8.html` · 커밋 7032ae7)**
  - HTTP 200(콘텐츠 갱신 확인) · 콘솔 오류 0 · 실패 요청 0.
  - 우하단 원형 로고 `(946,1138)` → 캔버스 좌상단 `(226,322)` 드래그(실제 마우스 down/move/up 24단계) → `logoX/logoY = -720/-816`, 히트박스 `(164,260,124,124)`로 따라옴 · 새 자리 `logoAt()` true / 옛 자리 false.
  - 6종 템플릿(도전·성장·용기·집중·스포츠·열정) 모두 오프셋 유지 + 히트박스 일치.
  - PNG 내보내기(`MAGAZINE.exportData()`) 1.5MB · 로고 중심 픽셀 `(70,35,35)` — 옮긴 자리에 로고가 그려짐. 새로고침 후 오프셋 유지, `로고 위치 초기화` → `(946,1138)` 복귀.
  - 폰 화면(390px) 모드 버튼 라벨 `✍️ 글자·로고` 잘림 없음(38px / 한 줄).
  - 스크린샷: `downloads/매거진-스튜디오-업그레이드-검증/logo-drag-live.png`(끌어 옮긴 직후) · `logo-drag-live-before.png`(원래 자리) · `logo-drag-live-templates.png` · `logo-drag-live-export.png`(저장한 PNG) · `logo-drag-live-phone.png`.
  - 단일 파일 `downloads/도장-매거진-스튜디오.html`(내 로고 업로드 → 끌기, 오류 0 · `logo-drag-singlefile-upload.png`) · `downloads/도장-매거진-스튜디오-체험판.html`(코드 게이트 정상 · 오류 0) · `trial.html` 재생성.

### 2026-12-18 — 하단·저작권 문구 분리 + 문구별 그림자·외곽선 토글 (35606d0)

관장님 요청: ① 하단 문구와 하단 저작권 문구를 **각각 독립적으로 선택·드래그 이동·크기·가로 폭·색상 조절** ② "글씨에 그림자를 따로따로 넣을수 있게"

- **저작권 문구 분리 (`copyright`)**
  - `TEXT_PARTS = ['header','badge','title','subtitle','quote','body','footer','copyright']` — 8번째 문구 키 `copyright`(라벨 `저작권`). `state.textStyles.copyright = {x,y,size,width,color}` 추가.
  - `copyrightLine()` 이 이제 `footer` 가 아니라 `copyright` 스타일(`partK`·`beginText`·`partInk`·`haloOn`·`markHit`)을 쓴다. `wrapSpaced()` 로 **가로 폭(40~300%)** 을 따라 오른쪽 정렬 그대로 줄이 늘어난다(기본 100% 1줄).
  - 06 문구 → `문구 꾸미기` 의 문구 칩과 캔버스 아래 이동 퀵 바에 **`저작권`** 칩이 생겼다(퀵 바는 `…하단 · 저작권 · 로고`, 폰 390px에서 두 줄로 접힘).
  - **예전 저장값 호환**: `textStyles.copyright` 가 없는 저장값은 `footer` 스타일을 그대로 물려받아 예전 표지 모습 유지. 예전 `titleColor`·`colorScope:'all'` 이전 저장값도 8개 문구에 그대로 적용.
- **문구별 그림자·외곽선 (`state.textHaloParts`)**
  - `textHaloParts = {header,badge,title,subtitle,quote,body,footer,copyright}` — 8개 문구 각각 true/false. 예전 `textHalo`(전체) 저장값은 **그 값이 8개 문구 기본값**으로 이어짐(켜짐/기본 → 모두 켜짐, `textHalo:false` → 모두 꺼짐). 저장은 `settingsSnapshot().textHaloParts`(기존 `textHalo` 도 함께 저장).
  - `haloOn(ctx, part)` · `titleShadowOn(ctx, blur, alpha, part)` 가 `haloPartOn(part)` 를 먼저 본다.
  - 06 문구 → `문구 꾸미기`: **`🖋 이 문구 그림자 · 외곽선`** 칩이 지금 고른 문구의 그림자만 켜고 끈다(보조 버튼 `전체 켜기` · `전체 끄기`). `이 문구 처음으로` 는 그 문구의 그림자도 기본(켜짐)으로 되돌림.
  - 6종 템플릿 모두 8개 문구가 반응: 제목·배지가 없던 그림자도 추가 — 밝은 바탕(CHALLENGE·GROWTH·SPORTS)의 제목은 옅은 어두운 그림자, SPORTS 제목·배지에 `titleShadowOn` 추가, CHALLENGE·집중·PASSION 배지와 GROWTH 태그(`tagBanner`)는 `haloOn`. 어두운 템플릿 제목은 예전 그대로(끄면 사라짐).
  - 확인·시험용 API: `MAGAZINE.haloParts()` · `halo(part)` · `setHalo(part,on)` · `setAllHalo(on)` · `textPart(part,{halo})`.
- **빌드·반영**: 정식판 원본 → `trial.html`(sync_trial) → `downloads/도장-매거진-스튜디오.html` · `…-체험판.html` · `…-웹앱.zip` · `daon-pro-j3qt85vzvkj8.html` · README.
- **검증(Playwright, 라이브 `daon-pro-j3qt85vzvkj8.html` · 커밋 35606d0)** — HTTP 200 · 콘솔 오류 0 · 실패 요청 0
  - 분리: 히트박스 `하단` (594,1197,428×61) / `저작권` (546,1294,476×52) 따로 잡힘.
  - 드래그(마우스 24단계): `하단` 을 (-288,-360) 옮김 → `footer {x:-288,y:-360}`, `copyright {0,0}` · 퀵 바 라벨 `하단`. 이어 `저작권` 을 (-456,-144) 옮김 → `copyright {x:-456,y:-144}` 히트박스 (90,1150), `footer` 히트박스 그대로, 라벨 `저작권`. `글자 위치 초기화` → 둘 다 `{0,0}`.
  - 스타일 독립: `하단` 크기 140% · 골드(#C89B3C) → `footer {size:140,color:#C89B3C}`, `저작권` 크기 130% · 가로 폭 45% · 레드(#D62828) → `copyright {size:130,width:45,color:#D62828}` (히트박스 331×90, 3줄). 내보낸 PNG 픽셀: 레드 2,168 · 골드 4,313. `이 문구 처음으로` → 각각 기본값.
  - 6종 템플릿(도전·성장·용기·집중·스포츠·열정): 모두 하단/저작권 히트박스 분리, 저작권만 (-120,-72) 드래그 → `copyright {x:-120,y:-72}` · `footer` 그대로.
  - 그림자: `부제` 칩 선택 → `haloChip aria-pressed` true→false 클릭, `하단` 도 끔(`haloParts {title:true, subtitle:false, footer:false, copyright:true}`). 전체 ON 기준 PNG 픽셀 차이 — `제목` 0 · `부제` 4,778 · `하단` 9,341 · `저작권` 0. 이어 `제목` 끄기 → 제목 영역 7,870 px 차이, 부제·하단·저작권 0 px. `전체 끄기` 8개 false · `전체 켜기` 8개 true · 새로고침 후 `{header,badge,title,quote,body:true / subtitle,footer,copyright:false}` 유지.
  - 폰 390px: `저작권` 칩 있음 · 퀵 바 scrollWidth 356 = clientWidth 356 · 가로 넘침 없음.
  - 라이브 `trial.html`(테스트용 로컬 허가로 게이트 통과, 서버 호출 없음): 8문구·그림자 8개 true·하단/저작권 히트박스 분리 확인(콘솔 404 1건은 favicon.ico).
  - 단일 파일 2종(`downloads/도장-매거진-스튜디오.html` · `…-체험판.html`, file://): 8문구 · 저작권만 크기 150% · 그림자 끔 반영 · PNG 내보내기 성공 · 오류 0.
  - 로컬 6종 템플릿 × 8문구 그림자 토글 픽셀 차이(모두 >0): CHALLENGE 7829/4560/7870/4778/16499/14160/9341/6967 · GROWTH 8500/2045/6532/6151/18292/14035/7599/5171 · COURAGE 7087/7285/4158/8339/16227/14373/4792/4474 · 집중 6924/1566/10122/9635/13198/16169/4743/4387 · SPORTS 8209/22962/14877/8535/16342/15663/10751/6967 · PASSION 6798/2158/8014/6528/13828/13530/4741/4249 (상단·배지·제목·부제·인용구·본문·하단·저작권 순).
  - 로컬 호환성: 예전 저장값 `textStyles.copyright` 없음 → `copyright` 가 `footer {x:12,y:-18,size:130,width:220,color:#C89B3C}` 물려받음 · `textHalo:false` → 8개 모두 false · 새 `textHaloParts` 저장값 그대로 복원.
  - 스크린샷(`downloads/매거진-스튜디오-업그레이드-검증/`): `footer-copyright-live-before.png` · `footer-copyright-live-dragged.png` · `footer-copyright-live-dragged-export.png` · `footer-copyright-live-styled.png` · `footer-copyright-live-styled-export.png` · `footer-copyright-live-tpl-{challenge,growth,courage,focus,sports,passion}.png` · `halo-live-all-on.png` · `halo-live-all-off.png` · `halo-live-title-on-subfooter-off.png` · `halo-live-title-off-subfooter-off.png` · `halo-live-preview-title-on-subfooter-off.png` · `halo-live-ui-title-on-subfooter-off.png` · `halo-live-phone.png` · `halo-live-trial-preview.png`.

### 2026-12-18 두 번째 수정 — 문구별 그림자 색 + 문구별 글씨체 (65a6085)

관장님 요청: ① "글자 그림자 색깔도 바꿀수 있으면 좋을것 같아" ② "그리고 다른 문구들도 글씨체를 바꿀수 있게 해줘"

**1) 문구별 그림자·외곽선 색 (`state.textShadowColors`)**
- 8개 문구(`header`·`badge`·`title`·`subtitle`·`quote`·`body`·`footer`·`copyright`)마다 **그림자·외곽선 색**을 따로 지정. 기본 `'auto'` = 지금까지의 자동 가독성 색(밝은 글씨엔 어두운 후광, 어두운 글씨엔 흰 후광)이라 예전 저장값(`textShadowColors` 없음)은 모습이 그대로다.
- `06 문구 → 문구 꾸미기`에 **`글씨 그림자 색`** 스와치 추가 — **기본 · 검정 · 흰색 · 네이비 · 골드 · 레드 + 컬러 피커(`input[type=color]`)** (기존 `글씨 색` UI와 같은 `.swatches` 행, 폰 390px에서 한 줄 304px 넘침 없음). `SHADOW_COLORS` · `setPartShadowColor(c, part, silent)` · `normalizeShadowColor()`(3/6자리 hex만 허용, 나머지 `'auto'`).
- **그림자가 꺼진 문구에 색을 고르면 자동으로 그 문구 그림자를 켜 준다**(`textHaloParts[part]=true`, 토스트에 `· 그림자도 켰어요`). `이 문구 처음으로`는 그림자 색도 `'auto'`로 되돌린다.
- 렌더: `titleShadowOn()`(제목·배지) → 고른 색이 있으면 `rgba(r,g,b,0.6)` 그림자(blur 10~24, offset 3). `haloOn()`(나머지 6개 문구 + GROWTH 태그 배지) → 후광 `rgba(r,g,b,0.9)` · 외곽선 `rgba(r,g,b,0.82)`. 6종 템플릿 모두 같은 함수를 쓰므로 그대로 반영.
- 저장: `settingsSnapshot().textShadowColors` · `loadSettings()`에서 문구별로 읽어 정규화. 확인용 API `MAGAZINE.shadowColors()` · `shadowColor(part)` · `setShadowColor(part, color)` · `textPart(part,{shadow})`.

**2) 문구별 글씨체 (`state.partFonts`)**
- 8개 문구마다 글씨체를 따로 저장 — `'template'`(그 자리의 템플릿 기본 글씨체) 또는 `FONT_OPTIONS` id(기본 10종 + 내 폰트 `custom_N`). `partFamily(part, base)` 하나로 `titleFam`·`quoteFam`·`subFam`·상단(헤더 글씨·VOL)·배지(6종 모두, GROWTH 태그 포함)·본문·하단·저작권(6종 모두)의 `setFont`/`autoSize`가 그 문구의 글씨체를 쓴다.
- `06 문구 → 글씨체` UI 정리 — 라벨 옆 **`· 제목에 적용`**(문구 꾸미기에서 고른 문구와 연동, `#fontTargetLab`), 칩 클릭 = 고른 문구 하나에만 적용(`setPartFont`), **`이 글씨체를 전체 문구에 적용`**(`#fontApplyAll`), `이 문구 처음으로`가 글씨체도 `'template'`로 되돌림. 기존 `인용구에도 같이 적용` 토글은 새 모델에 흡수해 뺐다.
- 내 폰트(`.ttf/.otf/.woff2`) 업로드 → 고른 문구에 바로 적용(토스트 `내 폰트를 넣었어요 · ○○ 글씨체로 적용했어요`) · 다른 문구에도 칩 한 번으로 적용 · `FONT_KEY` 저장값 그대로(재방문 시 `custom_N` 포함 복원).
- **예전 저장값 호환**: `partFonts`가 없는 저장값은 `titleFont` 하나가 제목·부제(+인용구)에 함께 쓰이던 때 그대로 옮긴다 — `title=subtitle=titleFont`, `quote = (quoteFont 또는 quoteUseTitleFont) ? titleFont : 'template'`, 나머지 `'template'`. 저장할 때도 `titleFont`·`quoteFont`·`quoteUseTitleFont`를 `partFonts`에서 계산해 함께 남긴다. 확인용 API `MAGAZINE.partFonts()` · `fontOf(part)` · `setFontOf(part, id)` · `applyFontAll()`.

**빌드·반영**: 정식판 원본 → `trial.html`(sync_trial) → `daon-pro-j3qt85vzvkj8.html`(make_daon_secret) → `downloads/도장-매거진-스튜디오.html` · `…-체험판.html` · `…-웹앱.zip`(build·build_trial) · README·DEPLOY. 커밋 `65a6085` 푸시 → 라이브 200(약 50초 뒤 갱신 확인).

**검증 ① 로컬 (Playwright, `daon-pro` 로컬 서버 · 결과 JSON `downloads/매거진-스튜디오-그림자-색상-검증/shadow-fonts-local-result.json`) — 콘솔 오류 0 · 실패 요청 0**
- 그림자 색: 스와치 6종 + 피커 = 7개(기본·검정·흰색·네이비·골드·레드) · 기본 8개 모두 `auto` · UI로 제목 골드·부제 레드 → 저장값 → 새로고침 후 유지(스와치 pressed·피커 `#00ff88` picked까지) · 본문 그림자 OFF에서 흰색 클릭 → `halo` true 자동 켜짐(`본문 그림자 색을 #FFFFFF으로 바꿨어요 · 그림자도 켰어요`) · `이 문구 처음으로` → `auto` · 잘못된 값(`red`)→`auto`, 3자리 hex `#abc`→`#ABC`.
- 그림자 색 6종 템플릿 × 8문구(문구별 색을 `auto`로 잠시 바꿔 PNG 픽셀 차이, 전부 >0): CHALLENGE 23039/10277/23581/6038/21836/25415/15916/16469 · GROWTH 23039/6415/22738/6913/33774/24158/24067/16469 · COURAGE 23039/134305/19156/7817/43994/24819/15682/16469 · 집중 23039/6859/43175/9079/37344/37807/15656/16469 · SPORTS 23039/121013/33164/8309/28318/26226/21745/16469 · PASSION 23039/7025/29236/7025/26178/23895/15928/16469 (상단·배지·제목·부제·인용구·본문·하단·저작권 순).
- 글씨체: 칩 10종 · 기본 8개 `template` · UI 클릭으로 8문구에 서로 다른 글씨체(상단 Do Hyeon · 배지 Noto Serif KR · 제목 Nanum Brush 붓 · 부제 Nanum Pen 손글씨 · 인용구 Jua · 본문 Black Han Sans · 하단 Gowun Batang · 저작권 Hahmlet) → `partFonts` 저장·새로고침 유지(칩 pressed·라벨 `· 제목에 적용`). `이 문구 처음으로`(부제) → 부제만 `template` · `이 글씨체를 전체 문구에 적용` → 8개 모두 같은 글씨체 · `MAGAZINE.fontOf/setFontOf` 동작.
- 글씨체 6종 템플릿 × 8문구(문구별 글씨체만 `template`로 바꿔 PNG 픽셀 차이, 전부 >0): CHALLENGE 24082/7381/55878/10094/27063/22946/16397/15869 · GROWTH 24110/6109/48907/10523/38526/22246/23408/15825 · COURAGE 24164/132971/36025/13468/42808/22342/16580/15873 · 집중 24173/7620/83119/15719/34677/33476/16481/15873 · SPORTS 24080/133161/86311/14206/28394/23664/19791/15869 · PASSION 24179/6777/58766/11318/27181/21133/16548/15867. 6종 모두 렌더에 쓴 글씨체 목록에 8종 패밀리가 모두 들어 있음.
- 내 폰트: `BlackHanSans.ttf` 업로드(본문 선택 중) → `partFonts.body='custom_1'` · 칩 11개(`내 폰트: BlackHanSans.ttf`) · 캔버스 `21px MagUserFont1` · `FONT_KEY` 저장 · 새로고침 후 유지 · 제목에도 클릭 한 번으로 적용(본문은 그대로).
- 예전 저장값: ① `titleFont:'jua', quoteFont:true`(partFonts 없음) → 제목·부제·인용구 `jua` ② `titleFont:'gowun', quoteUseTitleFont:false` → 제목·부제 `gowun`, 인용구 `template` ③ `titleFont:'custom_1', quoteUseTitleFont:true` → 셋 다 `custom_1`, 캔버스 `900 156px MagUserFont1` ④ 새 `partFonts` 저장값이 `titleFont`보다 우선.
- 폰 390px: 문서 폭 390 = 뷰포트 · 글씨체 칩 영역 328/328 · 그림자 스와치 304/304 · 넘침 없음.

**검증 ② 라이브 (`https://gunsik75-crypto.github.io/dojang-magazine-studio/daon-pro-j3qt85vzvkj8.html`, 커밋 65a6085 · 결과 JSON `shadow-fonts-live-result.json`) — HTTP 200 · 콘솔 오류 0 · 실패 요청 0**
- UI: 그림자 스와치 `기본·검정·흰색·네이비·골드·레드` + 픽커 · 글씨체 칩 10종 · 라벨 `· 제목에 적용` · `이 글씨체를 전체 문구에 적용` 있음(옛 `인용구에도 같이 적용` 없음).
- UI 클릭: 제목 그림자 골드(`#C89B3C`) · 제목 글씨체 Nanum Brush 붓 · 부제 그림자 레드(`#D62828`) · 부제 글씨체 Nanum Pen 손글씨, 나머지 6문구 글씨체도 클릭으로(Do Hyeon·Noto Serif KR·Jua·Black Han Sans·Gowun Batang·Hahmlet), 그림자 색은 나머지 6문구를 API로 서로 다른 밝은 색으로 → 저장값 확인 → **새로고침 후 모두 유지**(제목 골드 pressed `true`·제목 글씨체 pressed `brush`, 부제 레드 pressed `true`·`pen`, 라벨 `· 제목에 적용`).
- 캔버스·PNG: `exportData()` PNG 1,575,503 bytes. `fillText` 기록 — 제목 `도` `900 156px "Nanum Brush Script"` + `shadow rgba(200,155,60,0.6)`, 부제 `겨` `500 26px "Nanum Pen Script"` + `shadow rgba(214,40,40,0.9)` + 외곽선 `stroke rgba(214,40,40,0.82)`. 제목 그림자만 `auto`로 바꾸면 23,581px 차이(bbox 49,199~287,347) · 부제만 `auto` 6,038px(829,352~1016,395) · 제목 글씨체만 `template` 55,878px · 부제 글씨체만 `template` 10,094px. 6종 템플릿 모두 `allFontsPresent:true` · 골드 그림자 · 레드 그림자/외곽선 확인, PNG 1.58~1.96MB.
- 폰 390px: 문서 폭 390 · 글씨체 칩 328/328 · 그림자 스와치 304/304.
- 라이브 `trial.html` HTTP 200 · 코드 게이트 정상 표시 · 새 그림자 스와치·`이 글씨체를 전체 문구에 적용`·`· 제목에 적용` 라벨 존재(콘솔 404 1건은 favicon.ico).
- 단일 파일 2종(`downloads/도장-매거진-스튜디오.html`·`…-체험판.html`, file://)과 웹앱 zip(`index.html` 안에 `textShadowColors`·`partFonts` 포함) 재생성 확인 · 단일 파일 정식판에서 제목 골드 그림자·Jua, 부제 레드 그림자·Nanum Pen 적용 후 PNG 2.86MB 내보내기 성공 · 오류 0.

**스크린샷** (`downloads/매거진-스튜디오-그림자-색상-검증/`): `live-canvas-challenge-title-gold-subtitle-red.png` · `live-canvas-passion.png` · `live-export-challenge-title-gold-subtitle-red.png` · `live-export-{growth,courage,focus,sports,passion}.png` · `live-ui-deco-title-selected.png` · `live-ui-desktop.png` · `live-ui-phone-390-fonts.png` · `live-ui-section-phone-390.png` · 로컬 `ui-font-shadow-section-desktop.png` · `ui-deco-shadow-desktop.png` · `ui-deco-shadow-phone-390.png` · `ui-phone-390-fonts.png` · `canvas-shadow-fonts-challenge.png` · `canvas-shadow-fonts-passion.png` · `shadow-fonts-{challenge,growth,courage,focus,sports,passion}.png`.
- 시험 스크립트(저장소 밖): `tmp/halo/shadow_fonts_local.py` · `tmp/halo/shadow_fonts_live.py`.
