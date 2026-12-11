# 배포 방법

이 앱은 정적 파일 하나(`index.html`) + 샘플 이미지 하나입니다. 서버·빌드·로그인이 필요 없습니다.

## 지금 상태 (2026-12-11)

`@gunsik75-crypto` GitHub 연결로는 **저장소를 만들 수도, 푸시할 수도 없습니다.**

```
gh repo create dojang-magazine-studio --public
→ GraphQL: Resource not accessible by integration (createRepository)
gh repo list → []   (연결된 저장소 0개)
gh gist create → 403 GitHub request address is not permitted for credential use
```

원인은 Pickle의 GitHub App 설치에 **저장소 생성(Administration) 권한과 저장소 접근이 부여되지 않은 것**입니다. 대신 아래 세 방법 중 하나면 바로 배포됩니다.

## A. 저장소만 만들어 주면, 푸시·Pages 설정은 자동

1. https://github.com/new 에서
   - Repository name: `dojang-magazine-studio`
   - Public
   - Add a README file: 체크하지 않음
   - Create repository
2. 리니에게 "저장소 만들었어"라고 알려 주면 아래를 실행합니다(직접 실행해도 됩니다).

```bash
cd projects/dojang-magazine-studio
git remote add origin https://github.com/gunsik75-crypto/dojang-magazine-studio.git   # 이미 원격이 있으면 생략
git push -u origin main

# GitHub Pages 켜기 (main 브랜치 루트)
gh api -X POST repos/gunsik75-crypto/dojang-magazine-studio/pages \
  -f "source[branch]=main" -f "source[path]=/"

# 1~2분 뒤 확인
curl -s -o /dev/null -w "%{http_code}\n" https://gunsik75-crypto.github.io/dojang-magazine-studio/
```

배포 주소: `https://gunsik75-crypto.github.io/dojang-magazine-studio/`

## B. Pickle GitHub 연결 권한을 넓히는 경우

앱의 GitHub 연결 화면 → **Manage repositories** 에서 `dojang-magazine-studio`(또는 All repositories)를 선택하고, 권한에 **Contents: Read and write**, **Administration: Read and write**(저장소 생성·Pages 설정)를 허용합니다. 그 뒤 위 A의 명령을 그대로 실행합니다.

## C. GitHub 없이 바로 배포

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
