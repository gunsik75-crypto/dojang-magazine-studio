#!/usr/bin/env python3
"""도장 매거진 스튜디오 — 배포용 파일 만들기

index.html 하나를 고친 뒤 이 스크립트를 돌리면
  1) 단일 파일판 downloads/도장-매거진-스튜디오.html
     (샘플 사진을 data: URL로 품어 파일 하나만으로 열린다)
  2) 웹앱 묶음 downloads/도장매거진-스튜디오-웹앱.zip
     (index.html · README.md · DEPLOY.md · assets/ · .gitignore)
을 다시 만든다. 사용법:  python3 build.py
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


def main():
    index_path = os.path.join(HERE, 'index.html')
    with open(index_path, encoding='utf-8') as f:
        html = f.read()

    # 1) 단일 파일판: 샘플 사진을 data: URL로 넣는다
    rel = "assets/sample-dojang.jpg"
    marker = "var SAMPLE_SRC = '%s';" % rel
    if marker not in html:
        sys.exit('SAMPLE_SRC 줄을 찾지 못했습니다: %s' % marker)
    with open(SAMPLE, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode('ascii')
    single = html.replace(marker, "var SAMPLE_SRC = 'data:image/jpeg;base64,%s';" % b64)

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
    print(' ', single_path, len(single), 'bytes')
    print(' ', zip_path, os.path.getsize(zip_path), 'bytes')


if __name__ == '__main__':
    main()
