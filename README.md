# 느린 이유를 찾는 세 가지 시선

bpftrace, simpleperf, ftrace와 래핑 웹페이지를 소개하는 한국어 발표 HTML.

게시 주소: https://kz-webhost.github.io/performance-tools-talk/

[발표자용 공부자료](https://kz-webhost.github.io/performance-tools-talk/presenter-guide.html)는 슬라이드 번호별 해설과 예상 질문을 담는다. 슬라이드의 발표자 노트에서도 해당 장으로 이동할 수 있다.

- 본 발표 18장, 부록 2장. 방향키·Space로 이동, F 전체 화면, N 발표자 노트, O 목차.
- 15장에서 원격 화면으로 전환해 시연한다. 16장의 첫 사용 안내는 작성 가이드와 빈 영역을 제공한다.
- E로 빈 영역에 글·이미지를 넣는다. 브라우저에 자동 저장하며 HTML 저장으로 작성 내용을 포함한 단일 HTML을 받는다. 게시된 원본에는 반영되지 않는다.
- 인쇄 시 한 슬라이드 한 페이지. PDF 저장은 브라우저 인쇄 기능을 사용한다.
- 모든 CSS·JS는 index.html 안에 포함되어 오프라인으로도 발표 가능하다. 외부 링크와 별도 예제 다운로드에는 네트워크가 필요하다.
- 교육용 수치와 실제 실행 결과를 구분했다. macOS에서 제작했고 Linux/Android 수집 실행은 검증하지 않았다.
- bpftrace 예제는 0.24 문서 기준. 실제 환경의 지원·권한을 확인한다.

```sh
python3 tools/build.py
python3 tools/check.py
node --check assets/app.js
python3 -m http.server 8766 --bind 127.0.0.1
```

슬라이드와 상세 해설은 tools/build.py에서, 발표 대본과 예상 질문은 tools/presenter.py에서 수정한 후 다시 빌드한다. index.html과 presenter-guide.html은 생성물이다. slides.json은 게시하지 않는다.

모든 HTML에 noindex,nofollow,noimageindex를 유지한다. 검색 제외 요청은 접근 제어나 검색 미노출의 절대 보장이 아니다.
