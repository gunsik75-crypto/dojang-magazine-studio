#!/usr/bin/env python3
"""도장 매거진 스튜디오 — 체험판(DEMO) 단일 파일 배포판 만들기

demo.html 한 파일을 고친 뒤 이 스크립트를 돌리면
  downloads/도장-매거진-스튜디오-데모.html
(샘플 사진을 data: URL로 품어 파일 하나만으로 열리는 체험판)을 다시 만든다.
정식판 index.html·build.py는 건드리지 않는다. 사용법:  python3 build_demo.py
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS = os.path.normpath(os.path.join(HERE, '..', '..', 'downloads'))
SAMPLE = os.path.join(HERE, 'assets', 'sample-dojang.jpg')
DEMO_NAME = '도장-매거진-스튜디오-데모.html'

# 체험판임을 확인하는 표식 (demo.html이 맞는지, 워터마크 코드가 들어 있는지)
REQUIRED = [
    'var DEMO = {',
    "filename: '도장매거진-데모.png'",
    'function demoWatermark(',
]


def main():
    demo_path = os.path.join(HERE, 'demo.html')
    with open(demo_path, encoding='utf-8') as f:
        html = f.read()

    missing = [marker for marker in REQUIRED if marker not in html]
    if missing:
        sys.exit('demo.html에 체험판 표식이 없습니다: %s' % ', '.join(missing))

    # 단일 파일판: 샘플 사진을 data: URL로 넣는다
    rel = "assets/sample-dojang.jpg"
    marker = "var SAMPLE_SRC = '%s';" % rel
    if marker not in html:
        sys.exit('SAMPLE_SRC 줄을 찾지 못했습니다: %s' % marker)
    with open(SAMPLE, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode('ascii')
    single = html.replace(marker, "var SAMPLE_SRC = 'data:image/jpeg;base64,%s';" % b64)
    if 'data:image/jpeg;base64,' not in single:
        sys.exit('샘플 사진을 넣지 못했습니다')

    os.makedirs(DOWNLOADS, exist_ok=True)
    out_path = os.path.join(DOWNLOADS, DEMO_NAME)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(single)
    print('만들었습니다')
    print(' ', out_path, len(single), 'bytes')


if __name__ == '__main__':
    main()
