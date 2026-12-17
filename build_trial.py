#!/usr/bin/env python3
"""도장 매거진 스튜디오 — 4일 체험판 단일 파일 배포판 만들기

trial.html + trial-config.js 를 고친 뒤 이 스크립트를 돌리면
  downloads/도장-매거진-스튜디오-체험판.html
(설정과 샘플 사진을 파일 안에 품어, 파일 하나만 보내도 바로 열리는 체험판)을 다시 만든다.
정식판 index.html·데모 demo.html·build.py·build_demo.py 는 건드리지 않는다.
사용법:  python3 build_trial.py
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS = os.path.normpath(os.path.join(HERE, '..', '..', 'downloads'))
SAMPLE = os.path.join(HERE, 'assets', 'sample-dojang.jpg')
TRIAL_NAME = '도장-매거진-스튜디오-체험판.html'

# 체험판임을 확인하는 표식 (trial.html이 맞는지, 게이트·기간 잠금 코드가 들어 있는지)
REQUIRED = [
    'id="trialGate"',
    "licenseKey: 'daon_magazine_trial_license_v1'",
    'TRIAL.showEnded = function',
    'if (TRIAL.locked){',
]
CONFIG_TAG = '<script src="trial-config.js"></script>'
# 단일 파일판은 옆에 assets 가 없어 AI 라이브러리 번들을 파일 안에 품어 둔다(마지막 수단)
# import() 없이 바로 실행되는 iife 사본 — 피클 미리보기(pickle://)·file:// 에서도 동작
BUNDLE_MARKER = "var AI_BUNDLE_B64 = '';"
BUNDLE_CANDIDATES = ['vision_bundle.iife.js', 'vision_bundle.mjs']
AI_DIR = os.path.join(HERE, 'assets', 'ai')


def main():
    with open(os.path.join(HERE, 'trial.html'), encoding='utf-8') as f:
        html = f.read()
    with open(os.path.join(HERE, 'trial-config.js'), encoding='utf-8') as f:
        config = f.read()

    missing = [marker for marker in REQUIRED if marker not in html]
    if missing:
        sys.exit('trial.html에 체험판 표식이 없습니다: %s' % ', '.join(missing))

    if CONFIG_TAG not in html:
        sys.exit('trial.html에서 설정 파일 줄을 찾지 못했습니다: %s' % CONFIG_TAG)

    # 1) 설정 파일을 파일 안으로
    inline = '<script>\n' + config.rstrip() + '\n</script>'
    single = html.replace(CONFIG_TAG, inline)

    # 2) 샘플 사진을 data: URL 로
    rel = "assets/sample-dojang.jpg"
    marker = "var SAMPLE_SRC = '%s';" % rel
    if marker not in single:
        sys.exit('SAMPLE_SRC 줄을 찾지 못했습니다: %s' % marker)
    with open(SAMPLE, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode('ascii')
    single = single.replace(marker, "var SAMPLE_SRC = 'data:image/jpeg;base64,%s';" % b64)

    # 3) AI 라이브러리 번들을 파일 안으로
    if BUNDLE_MARKER in single:
        bundle_path = next((os.path.join(AI_DIR, n) for n in BUNDLE_CANDIDATES
                            if os.path.isfile(os.path.join(AI_DIR, n))), None)
        if not bundle_path:
            sys.exit('AI 엔진 파일을 찾지 못했습니다: ' + ', '.join(BUNDLE_CANDIDATES))
        with open(bundle_path, 'rb') as f:
            bb64 = base64.b64encode(f.read()).decode('ascii')
        single = single.replace(BUNDLE_MARKER, "var AI_BUNDLE_B64 = '%s';" % bb64)
        print('  품은 AI 엔진:', os.path.basename(bundle_path))
    else:
        print('주의: AI_BUNDLE_B64 표식이 없어 번들을 품지 못했습니다(외부 주소로만 불러옵니다)')

    if 'data:image/jpeg;base64,' not in single or 'MAGAZINE_TRIAL' not in single:
        sys.exit('단일 파일판을 만들지 못했습니다')

    os.makedirs(DOWNLOADS, exist_ok=True)
    out_path = os.path.join(DOWNLOADS, TRIAL_NAME)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(single)
    print('만들었습니다')
    print(' ', out_path, len(single), 'bytes')


if __name__ == '__main__':
    main()
