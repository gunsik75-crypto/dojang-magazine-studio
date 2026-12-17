#!/usr/bin/env python3
"""vision_bundle.mjs(ES 모듈) → vision_bundle.iife.js(일반 스크립트, 전역 객체)

왜 필요한가
  앱 안 미리보기(pickle://)나 file:// 처럼 http(s) 가 아닌 곳에서는 브라우저가
  `import()`(동적 모듈 불러오기)를 막는 경우가 있다. 그러면 AI 엔진을 아예 못 쓴다.
  이 번들은 끝에 `export{...}` 한 줄만 ES 모듈 문법이고 나머지는 평범한 자바스크립트라,
  그 한 줄을 `window.__MP_VISION__ = {...}` 로 바꾸면 일반 <script> 로도 그대로 쓸 수 있다.

사용법:  python3 tools/make_iife.py
결과:    assets/ai/vision_bundle.iife.js  (저장소에 함께 올린다)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = os.path.join(REPO, 'assets', 'ai', 'vision_bundle.mjs')
DST = os.path.join(REPO, 'assets', 'ai', 'vision_bundle.iife.js')

HEADER = (
    '/* 자동 생성 파일 — 직접 고치지 마세요. tools/make_iife.py 가 vision_bundle.mjs 에서 만듭니다.\n'
    '   ES 모듈의 마지막 export{...} 를 window.__MP_VISION__ = {...} 로 바꾼 것뿐입니다.\n'
    '   <script src> 로 불러오거나 eval 로 실행할 수 있어 import() 가 막힌 환경에서도 동작합니다. */\n'
)


def main():
    with open(SRC, encoding='utf-8') as f:
        src = f.read()

    # 마지막 export{ ... }; 를 찾는다 (여러 개면 마지막 것을 쓴다)
    matches = list(re.finditer(r'export\s*\{([^}]*)\}\s*;?', src))
    if not matches:
        sys.exit('vision_bundle.mjs 에서 export{...} 를 찾지 못했습니다')
    m = matches[-1]
    if m.end() < len(src.rstrip()) - 200:
        print('주의: export 뒤에 코드가 더 있습니다 — 마지막 export 하나만 바꿉니다')

    names = []
    for item in m.group(1).split(','):
        item = item.strip()
        if not item:
            continue
        if ' as ' in item:
            local, exported = [s.strip() for s in item.split(' as ', 1)]
        else:
            local = exported = item
        names.append('%s: %s' % (exported, local))

    global_assign = '\nwindow.__MP_VISION__ = {%s};\n' % ', '.join(names)
    out = HEADER + src[:m.start()] + global_assign + src[m.end():]

    # ES 모듈 문법이 남아 있으면 일반 스크립트로 못 쓴다
    leftover = re.search(r'^\s*(export|import)\b', out, re.M)
    if leftover:
        sys.exit('변환 뒤에도 ES 모듈 문법이 남아 있습니다: %r' % leftover.group(0))

    with open(DST, 'w', encoding='utf-8') as f:
        f.write(out)
    print('만들었습니다:', DST, len(out), 'bytes · 내보낸 이름 %d개' % len(names))


if __name__ == '__main__':
    main()
