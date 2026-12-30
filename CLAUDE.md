# 삼성스마트신경과 부산점 홈페이지 — 작업 안내

황재춘 원장(삼성스마트신경과 부산점)의 병원 홈페이지입니다. 답변은 한국어로, 의학 지식이 있는 원장님께 쉬운 말로 합니다.

## 주소와 배포

- 사이트: https://www.smartneuro.co.kr (www 없는 주소는 www로 넘어감)
- 저장소: GitHub `smartneuro3/homepage`, `main` 브랜치를 GitHub Pages가 그대로 배포 (빌드 도구 없음)
- `main`에 push하면 1~3분 뒤 반영. 확인: `curl -s "https://www.smartneuro.co.kr/파일?x=$RANDOM"`로 바뀐 내용 grep
- 도메인: 카페24(아이디 smartneuro)에서 구매 → 네임서버는 Cloudflare(dahlia/isaac.ns.cloudflare.com)
  - Cloudflare: A 4개(185.199.108~111.153), www CNAME → smartneuro3.github.io, SSL/TLS = Full
  - GitHub Pages 사용자 지정 도메인 = www.smartneuro.co.kr (`CNAME` 파일). 건드리지 말 것 — 예전에 바꿨다가 7시간 인증서 오류가 났음
- 카페24 이전 홈페이지(braindoctors.cafe24.com)는 더 이상 연결되지 않음. 카페24 도메인 서비스는 해지하면 안 됨(도메인 등록처)

## 파일 구조

- `index.html` 첫 화면. Design Component 런타임(`support.js`, `<x-dc>` 템플릿, `renderVals()`의 데이터)
  - 데이터: `doctors`, `facilityPhotos`, `equipmentItems`(정밀검사 10종, 첫 번째 MRI), `notices`, `heroPhotos`, `thumbs`
  - 섹션마다 `div.band` 배경색으로 구분(흰/크림/하늘/민트)
  - 맨 아래 `<!-- 알림 팝업 -->`: 팝업 5개(황재춘 원장 토요일 휴진 안내, MRI 도입, 수면다원검사 4,700례·양압기 1,000례 이상, 전문의 3인, 진료일정). 모두 270×630, 같은 틀
    - 진료일정 데이터: `HOLIDAYS`(법정공휴일 휴진, 대체공휴일은 진료), `HALF_DAYS`(지방선거일 = 오전 진료), `DOCTOR_OFF`(원장별 휴진일), `DOCTORS`(요일별 O/X 시간표)
    - 대통령·국회의원 선거일은 `HOLIDAYS`에 넣음(전일 휴진)
- `content.js` 질환·검사 글: `window.SN_ARTICLES = {slug: {parent, title, summary, blocks}}` (한 줄 JSON — Python으로 읽고 써야 안전)
  - blocks: `h2`, `h3`, `p`(segs: [[텍스트, 강조0/1]]), `ul`, `ctitle`+`check`, `img`({src, caption})
- `disease.html?d=slug`, `exam.html?slug=`(exams 데이터, photoSets), `clinic.html?slug=`(clinics, examMeta, mkExams), `tms.html`, `notices.html`, `columns.html`(원장칼럼 = content.js 질환 글 목록)
- `assets/photos/` 사진. 사진을 고쳐서 다시 올릴 때는 **파일 이름을 바꿔서**(`-v2`, `-v3`) 참조를 모두 고칠 것 — Cloudflare/브라우저 캐시 때문에 같은 이름이면 예전 사진이 보임
- `assets/blog.json` 블로그 4개 + 유튜브 최신 영상. `python3 scripts/update_blog.py`로 갱신 후 push ("블로그 갱신" 요청 시)
- `sitemap.xml`, `robots.txt`, 각 페이지 canonical = www 주소. 네이버 서치어드바이저 등록 완료(소유확인 meta는 index.html)

## 자주 하는 작업

- 휴진일 추가: `index.html`의 `DOCTOR_OFF`에 `'YYYY-MM-DD': ['이름']`
- 평소 휴진 시간에 특별히 진료: `DOCTOR_EXTRA` / 토요일 근무가 평소 주차와 다른 달: `SAT_WORK`(진료하는 토요일 날짜, 토요일 안내 팝업에도 반영됨)
- 다음 달 일정을 미리 띄우기: `index.html`의 `SHOW_EARLY`에 `'보여 줄 달(YYYY-MM)': '시작일(YYYY-MM-DD)'`
- 공지: `index.html`의 `notices`(제목·날짜)와 `notices.html`(본문 포함) 둘 다 수정
- 정밀검사 추가: `index.html` equipmentItems + thumbs, `exam.html` exams + photoSets, `clinic.html` examMeta + 관련 클리닉 exams, `content.js`의 `exam-슬러그` 글, `sitemap.xml`
- 수정 후 확인: 로컬 미리보기(아무 폴더에서 `python3 -m http.server`)나 실제 사이트에서 휴대폰 폭(375px)과 데스크톱(1280px) 둘 다 확인

## 원장 진료 시간 (현재)

- 병원: 평일 09:00–18:00(화·목 19:00까지), 토 08:30–13:00, 점심 12:30–14:00, 일요일·법정공휴일 휴진
- 황재춘: 수 오후 휴진, 화·목 야간 진료, 토요일은 1·3·5주 진료(2·4주 휴진, 2027년 1월부터)
- 여승현: 목 오전·화 오후 휴진, 토요일은 2·4주 진료
- 은정익: 화 오전·목 오후 휴진, 토요일 매주 진료 (2026년 9월부터)
- MRI: 2026년 12월 1일부터 뇌 MRI·MRA, 척추 MRI(경추·요추 통증, 디스크)

## 지켜야 할 것

- 의료광고: 치료 전후 비교 사진 금지. "유일·4,700례·1,000례" 같은 표현은 사실 확인이 되는 것만. 과장 표현 피하기
- 남의 그림·글은 허락 없이 쓰지 않음(출처 표기만으로는 부족)
- 환자 정보가 보이는 사진·화면은 절대 올리지 않음(예약표, 검사 화면의 이름 등은 잘라내기)
- 병원 컴퓨터의 검사결과 프로그램·MRI 처방 도우미(환자 정보)는 이 저장소와 섞지 않음
- 비밀번호·토큰은 Claude가 입력하지 않음 — 원장님이 직접
