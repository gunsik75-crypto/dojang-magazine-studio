/* ============================================================
   도장 매거진 스튜디오 — 4일 체험판 설정
   ------------------------------------------------------------
   이 파일 하나만 고치면 됩니다. 고친 뒤 저장하고 새로고침하면 반영됩니다.
   ============================================================ */
window.MAGAZINE_TRIAL = {
  /* ① 체험 코드 확인 서버 주소 (구글 Apps Script 웹앱 URL)
        예) 'https://script.google.com/macros/s/AKfycbx.../exec'
        ※ 비어 있으면 체험판이 열리지 않고 "서버가 연결되지 않았습니다"만 뜹니다. */
  apiUrl: 'https://script.google.com/macros/s/AKfycbznN82ox-I5Aig7R_8Kky7nXN_21BMo2PcDP3oefsUZ10Y6JZVsQIh5bnzQq0LVKgIwNQ/exec',

  /* ② 체험 기간(일). 그대로 4일입니다. */
  days: 4,

  /* ③ 정식판 문의처 — 비워 두면 "체험판을 보내드린 곳에 문의" 문구가 나옵니다.
        예) contact: '010-0000-0000',  contactHref: 'tel:010-0000-0000'
        카카오톡 채널을 쓰면 contactHref 에 링크를 넣어도 됩니다. */
  contact: '',
  contactHref: ''
};
