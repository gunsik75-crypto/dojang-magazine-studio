#!/usr/bin/env python3
"""도장 매거진 스튜디오 — 배포용 파일 만들기

정식판 원본(비공개) `projects/dojang-magazine-studio-private/index.html` 하나를 고친 뒤
이 스크립트를 돌리면
  1) 단일 파일판 downloads/도장-매거진-스튜디오.html
     (샘플 사진을 data: URL로 품어 파일 하나만으로 열린다)
  2) 웹앱 묶음 downloads/도장매거진-스튜디오-웹앱.zip
     (정식판 index.html · README.md · DEPLOY.md · assets/ · .gitignore)
을 다시 만든다.

※ 2026-12-17 부터 공개 저장소의 index.html 은 "체험판으로 보내는 잠금 페이지"다.
   정식판 소스를 이 저장소에 두면 누구나 주소로 받아 갈 수 있어서,
   정식판 원본은 저장소 밖(projects/dojang-magazine-studio-private/)에 둔다.

사용법:  python3 build.py
"""
import base64
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS = os.path.normpath(os.path.join(HERE, '..', '..', 'downloads'))
SAMPLE = os.path.join(HERE, 'assets', 'sample-dojang.jpg')
SINGLE_NAME = '도장-매거진-스튜디오.html'
ZIP_NAME = '도장매거진-스튜디오-웹앱.zip'

# 정식판 원본 후보 — 앞에서부터 찾아 쓴다. (저장소 안 index.html 은 잠금 페이지라 표식이 없다)
SRC_CANDIDATES = [
    os.path.normpath(os.path.join(HERE, '..', 'dojang-magazine-studio-private', 'index.html')),
    os.path.join(HERE, 'index.html'),
]
SAMPLE_MARKER = "var SAMPLE_SRC = 'assets/sample-dojang.jpg';"
# 단일 파일판은 옆에 assets 폴더가 없으므로 AI 라이브러리 번들을 파일 안에 품어 둔다(마지막 수단).
# import() 없이 바로 실행되는 iife 사본을 넣는다 — 피클 미리보기(pickle://)·file:// 에서도 동작.
BUNDLE_MARKER = "var AI_BUNDLE_B64 = '';"
BUNDLE_CANDIDATES = ['vision_bundle.iife.js', 'vision_bundle.mjs']
AI_DIR = os.path.join(HERE, 'assets', 'ai')
# 웹앱 묶음에 함께 넣을 AI 파일(외부 CDN 없이도 인물 콜라주가 동작하도록)
AI_ENTRIES = [
    'vision_bundle.iife.js',
    'vision_bundle.mjs',
    'wasm/vision_wasm_internal.js',
    'wasm/vision_wasm_internal.wasm',
    'wasm/vision_wasm_nosimd_internal.js',
    'wasm/vision_wasm_nosimd_internal.wasm',
    'selfie_segmenter.tflite',
    'magic_touch.tflite',
    'NOTICE.md',
]


def find_source():
    for path in SRC_CANDIDATES:
        if not os.path.isfile(path):
            continue
        with open(path, encoding='utf-8') as f:
            html = f.read()
        if SAMPLE_MARKER in html:
            return path, html
    sys.exit(
        '정식판 원본을 찾지 못했습니다.\n'
        '  찾아본 곳:\n' + '\n'.join('    ' + p for p in SRC_CANDIDATES) + '\n'
        '  정식판 원본(표식 "%s" 이 있는 파일)을 첫 번째 경로에 두고 다시 실행해 주세요.' % SAMPLE_MARKER
    )


def main():
    index_path, html = find_source()

    # 1) 단일 파일판: 샘플 사진과 AI 라이브러리 번들을 파일 안에 품는다
    with open(SAMPLE, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode('ascii')
    single = html.replace(SAMPLE_MARKER, "var SAMPLE_SRC = 'data:image/jpeg;base64,%s';" % b64)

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

    os.makedirs(DOWNLOADS, exist_ok=True)
    single_path = os.path.join(DOWNLOADS, SINGLE_NAME)
    with open(single_path, 'w', encoding='utf-8') as f:
        f.write(single)

    # 2) 웹앱 묶음 — assets/ai 를 함께 넣어 외부 CDN 없이도 인물 콜라주가 동작하게 한다
    entries = [
        ('index.html', index_path),
        ('README.md', os.path.join(HERE, 'README.md')),
        ('DEPLOY.md', os.path.join(HERE, 'DEPLOY.md')),
        ('assets/sample-dojang.jpg', SAMPLE),
        ('.gitignore', os.path.join(HERE, '.gitignore')),
    ]
    for rel in AI_ENTRIES:
        entries.append(('assets/ai/' + rel, os.path.join(AI_DIR, rel)))
    zip_path = os.path.join(DOWNLOADS, ZIP_NAME)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc, path in entries:
            z.write(path, arc)

    print('만들었습니다')
    print('  원본:', index_path)
    print(' ', single_path, len(single), 'bytes')
    print(' ', zip_path, os.path.getsize(zip_path), 'bytes')


if __name__ == '__main__':
    main()
