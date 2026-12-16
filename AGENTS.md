# 게시 규칙

- 모든 공개 HTML과 HTML 생성기에 noindex,nofollow,noimageindex를 유지한다.
- HTML의 noindex를 읽을 수 있도록 robots.txt에서 HTML 크롤링을 허용한다.
- 15장은 원격 시연으로 전환하는 화면이며 ‘시연’만 표시한다. 16장의 첫 사용 안내는 사용자가 실제 내용을 제공할 때까지 작성 가이드와 빈 영역을 둔다.
- 배포 전 python3 tools/build.py, python3 tools/check.py, node --check assets/app.js를 실행한다.
- 배포 후 실제 URL의 noindex와 루트 목록 링크를 확인한다.
- 새 폴더 게시 시 kz-webhost-home의 catalog.json과 정적 index.html을 갱신한다.
