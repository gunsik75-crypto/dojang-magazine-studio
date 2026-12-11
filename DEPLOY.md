# 배포 방법

이 앱은 정적 파일 하나(`index.html`) + 샘플 이미지 하나입니다. 서버·빌드·로그인이 필요 없습니다.

## 지금 상태 (2026-12-11 20:45)

- 소스는 GitHub 공개 저장소 **`gunsik75-crypto/dojang-magazine-studio`** 의 `main` 브랜치에 올라가 있습니다.
  (`index.html`, `demo.html`, `assets/sample-dojang.jpg`, `README.md`, `DEPLOY.md` 등)
- 남은 것은 **GitHub Pages 켜기 한 단계**입니다. Pickle의 GitHub 연결(App)에는 Pages 설정 권한이
  없어서 API로는 켤 수 없습니다(`403 Resource not accessible by integration`).
  같은 이유로 `.github/workflows/` 파일도 푸시할 수 없습니다(`workflows` 권한 없음).

### 한 번만 해 주세요 (1분)

1. https://github.com/gunsik75-crypto/dojang-magazine-studio/settings/pages 열기
2. **Source** → `Deploy from a branch`
3. **Branch** → `main`, 폴더 `/ (root)` → **Save**
4. 1~2분 뒤 아래 주소가 열립니다 (처음 잠깐은 404일 수 있습니다)

- 정식판 주소: https://gunsik75-crypto.github.io/dojang-magazine-studio/
- 체험판 주소: https://gunsik75-crypto.github.io/dojang-magazine-studio/demo.html

한 번 켜 두면 이후 `main`에 푸시할 때마다 자동으로 다시 배포됩니다. 워크플로 파일도, 추가 설정도 필요 없습니다.

## 확인 명령

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://gunsik75-crypto.github.io/dojang-magazine-studio/
curl -s -o /dev/null -w "%{http_code}\n" https://gunsik75-crypto.github.io/dojang-magazine-studio/demo.html
```

`200` 이면 정상입니다.

## 푸시하는 방법 (다음에 고쳤을 때)

```bash
cd projects/dojang-magazine-studio
git add -A
git commit -m "표지 템플릿 수정"
git push
```

`origin`은 이미 `https://github.com/gunsik75-crypto/dojang-magazine-studio.git` 로 연결되어 있습니다.

## Pickle GitHub 연결 권한을 넓히는 경우

앱의 GitHub 연결 화면 → **Manage repositories** 에서 `dojang-magazine-studio`(또는 All repositories)를 선택하고
**Contents: Read and write**, **Pages: Read and write**(Pages 설정), **Workflows: Read and write**(Actions 배포를 쓸 경우)를
허용하면, 위 Pages 켜기와 워크플로 푸시도 자동으로 할 수 있습니다. 지금은 이 권한이 없어서 직접 한 번 눌러 주셔야 합니다.

## GitHub 없이 바로 배포하는 대안

- **Netlify Drop** — https://app.netlify.com/drop 에 `projects/dojang-magazine-studio` 폴더를 끌어다 놓으면 URL이 나옵니다(로그인 필요, 무료).
- **Vercel / Cloudflare Pages** — 같은 방식으로 폴더 업로드.
- **단일 파일** — `downloads/도장-매거진-스튜디오.html` 파일 하나만 아무 웹 호스팅에 올려도 동작합니다(샘플 사진이 파일 안에 들어 있음). 파일을 그대로 카톡·메일로 보내 더블클릭해도 열립니다.

## 배포용 파일 다시 만들기

`index.html`을 고친 뒤에는 아래 한 줄로 단일 파일판과 웹앱 zip을 다시 만듭니다.

```bash
cd projects/dojang-magazine-studio
python3 build.py
```

- `downloads/도장-매거진-스튜디오.html` — 샘플 사진을 파일 안에 품은 단일 파일판
- `downloads/도장매거진-스튜디오-웹앱.zip` — index.html · README.md · DEPLOY.md · assets/ · .gitignore

## 판매용으로 배포할 때 체크

- 앱 코드에는 도장별 데이터가 들어 있지 않습니다. 각 관장님이 자기 브라우저에서 이름·로고·사진을 넣습니다(`localStorage`).
- 올린 사진은 서버로 가지 않습니다. AI 모델과 폰트만 CDN에서 받습니다.
- 도메인을 붙이면 `CNAME` 파일을 저장소 루트에 추가하면 됩니다.
