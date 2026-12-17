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

    # 1) 단일 파일판: 샘플 사진을 data: URL로 넣는다
    with open(SAMPLE, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode('ascii')
    single = html.replace(SAMPLE_MARKER, "var SAMPLE_SRC = 'data:image/jpeg;base64,%s';" % b64)

    os.makedirs(DOWNLOADS, exist_ok=True)
    single_path = os.path.join(DOWNLOADS, SINGLE_NAME)
    with open(single_path, 'w', encoding='utf-8') as f:
        f.write(single)

    # 2) 웹앱 묶음
    entries = [
        ('index.html', index_path),
        ('README.md', os.path.join(HERE, 'README.md')),
        ('DEPLOY.md', os.path.join(HERE, 'DEPLOY.md')),
        ('assets/sample-dojang.jpg', SAMPLE),
        ('.gitignore', os.path.join(HERE, '.gitignore')),
    ]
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
