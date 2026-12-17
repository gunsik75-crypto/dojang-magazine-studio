# assets/ai — 앱에 직접 넣어 둔 AI 라이브러리·모델

외부 CDN(`cdn.jsdelivr.net` · `unpkg.com` · `fastly.jsdelivr.net`)이 막힌 환경에서도
`👥 인물 전체` · `✨ 인물 콕 찍기` 가 동작하도록, 라이브러리·wasm·모델 파일을 앱과 같은 주소에 둔 사본입니다.

| 파일 | 출처 | 크기 | 라이선스 |
| --- | --- | --- | --- |
| `vision_bundle.mjs` | npm `@mediapipe/tasks-vision@0.10.14` → `vision_bundle.mjs` | 136,870 B | Apache-2.0 |
| `wasm/vision_wasm_internal.js` | 같은 패키지 `wasm/` | 209,826 B | Apache-2.0 |
| `wasm/vision_wasm_internal.wasm` | 같은 패키지 (SIMD 지원 브라우저) | 9,423,986 B | Apache-2.0 |
| `wasm/vision_wasm_nosimd_internal.js` | 같은 패키지 (SIMD 미지원 브라우저) | 209,735 B | Apache-2.0 |
| `wasm/vision_wasm_nosimd_internal.wasm` | 같은 패키지 | 9,294,247 B | Apache-2.0 |
| `selfie_segmenter.tflite` | `storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/` | 249,537 B | Apache-2.0 |
| `magic_touch.tflite` | `storage.googleapis.com/mediapipe-models/interactive_segmenter/magic_touch/float32/1/` | 6,227,884 B | Apache-2.0 |

- 내려받은 날: 2026-12-17
- SHA-256
  - `selfie_segmenter.tflite` `191ac9529ae506ee0beefa6b2c945a172dab9d07d1e802a290a4e4038226658b`
  - `magic_touch.tflite` `e24338a717c1b7ad8d159666677ef400babb7f33b8ad60c4d96db4ecf694cd25`
  - `wasm/vision_wasm_internal.wasm` `f82a8e6c05e08a44cc9f9e7ec5f845935bcbb1b1500ebe8c2f4812fb4e2917dc`
  - `wasm/vision_wasm_nosimd_internal.wasm` `38b61feab2fd7934e05cbe9f68baa308978a5e3b7f85c1913bb8ae89b8ef8b97`
- 두 `.wasm` 을 모두 두는 이유: MediaPipe `FilesetResolver` 가 브라우저의 WebAssembly SIMD 지원을 확인해
  `vision_wasm_internal`(SIMD) 또는 `vision_wasm_nosimd_internal` 을 골라 받기 때문입니다.
- 사진은 이 파일들을 쓰더라도 브라우저 밖으로 나가지 않습니다(모델은 내려받기만 함).
