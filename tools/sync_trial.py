#!/usr/bin/env python3
"""정식판 원본 → 체험판(trial.html) 동기화

정식판 원본(projects/dojang-magazine-studio-private/index.html)만 고친 뒤 이 스크립트를 돌리면
  projects/dojang-magazine-studio/trial.html
을 다시 만든다. 체험판 전용 부분(코드 게이트 CSS·HTML·TRIAL 스크립트·저장 잠금)은
tools/trial_parts/ 에 그대로 보관해 두고 여기서 끼워 넣는다.

사용법:  python3 tools/sync_trial.py   (이 폴더 = projects/dojang-magazine-studio)
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)                      # projects/dojang-magazine-studio
SRC = os.path.join(os.path.dirname(REPO), 'dojang-magazine-studio-private', 'index.html')
DST = os.path.join(REPO, 'trial.html')
PARTS = os.path.join(HERE, 'trial_parts')
OLD = DST


def read(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    with io.open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def extract_parts():
    """지금의 trial.html(구 버전 기준)에서 체험판 전용 조각을 뽑아 둔다."""
    if os.path.isdir(PARTS) and os.path.isfile(os.path.join(PARTS, 'trial.js')):
        print('trial_parts/ 이미 있음 — 그대로 사용')
        return
    os.makedirs(PARTS, exist_ok=True)
    cur = read(OLD)

    css_start = cur.index('  /* ---------- 체험판(TRIAL) — 코드 게이트 · 4일 잠금 ---------- */')
    css_end = cur.index('\n</style>', css_start)
    write(os.path.join(PARTS, 'trial.css'), cur[css_start:css_end].rstrip() + '\n')

    m = re.search(r'  <span class="trial-badge"[^\n]*\n', cur)
    if not m:
        sys.exit('배지 줄을 찾지 못했습니다')
    write(os.path.join(PARTS, 'badge.html'), m.group(0))

    note_start = cur.index('<p class="trial-note"')
    note_end = cur.index('<main class="app">', note_start)
    write(os.path.join(PARTS, 'note.html'), cur[note_start:note_end].rstrip() + '\n\n')

    m = re.search(r'<p class="credits">[^\n]*</p>\n', cur)
    write(os.path.join(PARTS, 'credits.txt'), m.group(0))

    gate_start = cur.index('<div class="trial-gate" id="trialGate" hidden>')
    gate_end = cur.index('<div class="toast" id="toast"', gate_start)
    write(os.path.join(PARTS, 'gate.html'), cur[gate_start:gate_end].rstrip() + '\n\n')

    cfg_start = cur.index('<!-- 체험 코드 확인 서버 주소 등')
    cfg_end = cur.index('<script src="trial-config.js"></script>', cfg_start) + len('<script src="trial-config.js"></script>\n')
    write(os.path.join(PARTS, 'config.html'), cur[cfg_start:cfg_end])

    js_start = cur.index('  /* ============================================================\n     체험판(TRIAL) — 입구 코드 게이트')
    js_end = cur.index('  /* 1.0× 에서도 사진을', js_start)
    write(os.path.join(PARTS, 'trial.js'), cur[js_start:js_end].rstrip() + '\n\n')

    m = re.search(r'  function savePng\(\)\{\n    if \(TRIAL\.locked\)\{\n      TRIAL\.showEnded\(\);\n      return;\n    \}\n', cur)
    if not m:
        sys.exit('savePng 잠금 코드를 찾지 못했습니다')
    write(os.path.join(PARTS, 'savepng.js'), m.group(0))
    print('trial_parts/ 추출 완료')


def part(name):
    return read(os.path.join(PARTS, name))


def rep(html, old, new, tag, count=1):
    n = html.count(old)
    if n != count:
        sys.exit('[FAIL] %s: 기대 %d곳, 실제 %d곳' % (tag, count, n))
    return html.replace(old, new)


def main():
    extract_parts()
    html = read(SRC)

    # 1) 제목 · 설명 · noindex
    html = rep(html,
        '<title>도장 매거진 스튜디오 · 태권도장 표지 만들기</title>\n'
        '<meta name="description" content="태권도장 관장님을 위한 매거진 표지 스튜디오. 사진 한 장과 도장 이름만 넣으면 1080×1350 표지 6종을 만들고 PNG로 저장할 수 있어요." />',
        '<title>도장 매거진 스튜디오 · 4일 체험판 (TRIAL)</title>\n'
        '<meta name="description" content="태권도장 관장님을 위한 매거진 표지 스튜디오 4일 체험판. 받으신 코드를 넣으면 표지 6종과 모든 기능(인물 콕 찍기·배경 프레임·글자 이동)을 4일 동안 그대로 써 볼 수 있어요." />\n'
        '<meta name="robots" content="noindex" />',
        'head')

    # 2) 체험판 CSS
    html = rep(html, '\n</style>', '\n' + part('trial.css') + '</style>', 'css')

    # 3) 배지
    m = re.search(r'  <button class="help-btn"[^\n]*</button>\n', html)
    if not m:
        sys.exit('[FAIL] help-btn 줄')
    html = html[:m.end()] + part('badge.html') + html[m.end():]

    # 4) 체험 안내 · 만료 배너
    html = rep(html, '<main class="app">', part('note.html') + '<main class="app">', 'note')

    # 5) 크레딧 줄
    html = re.sub(r'<p class="credits">[^\n]*</p>\n', part('credits.txt'), html, count=1)

    # 6) 코드 게이트 · 만료 모달
    html = rep(html, '<div class="toast" id="toast"', part('gate.html') + '<div class="toast" id="toast"', 'gate')

    # 7) 설정 스크립트
    m = re.search(r'<input type="file" id="fileInput"[^\n]*\n', html)
    if not m:
        sys.exit('[FAIL] fileInput 줄')
    html = html[:m.end()] + '\n' + part('config.html') + html[m.end():]

    # 8) TRIAL 스크립트 (앱 상수 뒤)
    html = rep(html, '  /* 1.0× 에서도 사진을 조금씩 움직일 수 있게 남기는 여유(cover 스케일 × 이 값) */',
        part('trial.js') + '  /* 1.0× 에서도 사진을 조금씩 움직일 수 있게 남기는 여유(cover 스케일 × 이 값) */',
        'trialjs')

    # 9) 저장 잠금
    html = rep(html, '  function savePng(){\n', part('savepng.js'), 'savepng')

    # 10) 내보내기 잠금 + trial 노출
    html = rep(html,
        "    exportData: function(){ drawNow(); var c = mk(); paint(c.getContext('2d'), true); return c.toDataURL('image/png'); },",
        "    exportData: function(){\n"
        "      if (TRIAL.locked){ TRIAL.showEnded(); return null; }\n"
        "      drawNow(); var c = mk(); paint(c.getContext('2d'), true); return c.toDataURL('image/png');\n"
        "    },",
        'exportData')

    html = rep(html,
        "      syncAll: syncAllUI\n    }\n  };",
        "      syncAll: syncAllUI\n    },\n    trial: TRIAL\n  };\n\n"
        "  /* 체험판 문 — 코드 확인 뒤에 앱이 열린다 */\n"
        "  TRIAL.wire();\n"
        "  TRIAL.init();",
        'tail')

    if 'MAGAZINE_TRIAL' not in html or 'trialGate' not in html:
        sys.exit('[FAIL] 체험판 표식이 빠졌습니다')

    write(DST, html)
    print('동기화 완료:', DST, len(html), 'bytes')


if __name__ == '__main__':
    main()
