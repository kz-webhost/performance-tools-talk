"""Render the presenter study guide alongside the deck."""

from html import escape
import re


GROUPS = (
    ('시작과 도구 선택', 1, 5),
    ('simpleperf', 6, 9),
    ('ftrace', 10, 12),
    ('bpftrace', 13, 15),
    ('웹페이지 시연', 16, 16),
    ('정리와 부록', 17, 19),
)

FTRACE_ROLES = '''<section class="trace-roles" aria-labelledby="trace-roles-title">
  <h3 id="trace-roles-title">ftrace의 Producer와 Consumer</h3>
  <ol class="trace-flow">
    <li><strong>Producer · 커널의 기록 코드</strong><span>스케줄러에서 <code>sched_switch</code>가 발생하면, 활성화된 ftrace 이벤트가 필터 조건에 맞는 전환을 기록합니다.</span></li>
    <li><strong>CPU별 링 버퍼</strong><span>이벤트의 시각과 필드(<code>prev_pid</code>, <code>next_pid</code> 등)를 읽을 때까지 담아 두는 커널 메모리입니다.</span></li>
    <li><strong>Consumer · 읽는 프로세스</strong><span><code>cat trace_pipe</code> 같은 프로세스가 버퍼의 기록을 꺼냅니다. 읽은 기록은 소비되며 버퍼가 비면 다음 이벤트를 기다립니다.</span></li>
  </ol>
  <h4><code>trace</code>와 <code>trace_pipe</code>를 언제 쓰나요?</h4>
  <dl class="trace-readers">
    <dt><code>cat trace</code></dt><dd>발표의 짧은 수집처럼 기록을 멈춘 뒤, 버퍼에 남은 내용을 확인합니다. 읽은 기록을 소비하지 않아 버퍼가 그대로면 다시 볼 수 있습니다.</dd>
    <dt><code>cat trace_pipe</code></dt><dd>수집 중 들어오는 이벤트를 실시간으로 읽을 때 사용합니다. 같은 인스턴스에서 이미 꺼낸 이벤트는 다른 <code>trace_pipe</code> 읽기에도 다시 나오지 않습니다.</dd>
  </dl>
  <p>기록 속도가 읽는 속도보다 빨라 버퍼가 가득 차면 유실이 생길 수 있습니다. 기본인 <code>overwrite=1</code>에서는 오래된 기록을 덮어씁니다. <code>overwrite=0</code>(producer/consumer 모드)에서는 빈 공간이 생길 때까지 새 기록이 버려집니다. 두 모드 모두 기록자와 읽는 쪽의 역할은 같습니다.</p>
  <p class="sources"><a href="https://docs.kernel.org/trace/ftrace.html#trace-pipe">Linux 커널 문서 · trace와 trace_pipe</a> · <a href="https://docs.kernel.org/trace/ring-buffer-design.html#the-generic-ring-buffer">Linux 커널 문서 · 링 버퍼 동작</a></p>
</section>'''

UNWINDING_FIGURE = '''<figure class="unwind-diagram" aria-labelledby="unwind-title">
  <h3 id="unwind-title">FP와 DWARF로 같은 호출 스택 복원하기</h3>
  <div class="unwind-sample">
    <strong>샘플이 찍힌 함수</strong> <code>parsePayload</code>
    <code>SP = 0x1000</code> <code>FP(x29) = 0x1010</code>
  </div>
  <div class="unwind-methods">
    <div class="unwind-method unwind-fp">
      <h4>FP로 프레임 연결 따라가기</h4>
      <p><code>x29</code>가 가리키는 프레임 레코드에서 이전 FP와 복귀 주소를 읽습니다.</p>
      <ol>
        <li>
          <strong><code>parsePayload</code>의 레코드</strong>
          <dl>
            <dt><code>[FP]</code></dt><dd>이전 FP <code>0x1040</code></dd>
            <dt><code>[FP + 8]</code></dt><dd><code>decodeMessage</code> 안의 복귀 주소</dd>
          </dl>
        </li>
        <li>
          <strong><code>decodeMessage</code>의 레코드</strong>
          <p>이전 FP인 <code>0x1040</code>을 따라갑니다.</p>
          <dl>
            <dt><code>[FP + 8]</code></dt><dd><code>handleRequest</code> 안의 복귀 주소</dd>
          </dl>
        </li>
      </ol>
    </div>
    <div class="unwind-method unwind-dwarf">
      <h4>DWARF 복원 규칙 적용하기</h4>
      <p>실행 위치에 맞는 CFI 규칙을 찾아, 수집한 레지스터와 스택 사본에 적용합니다.</p>
      <ol>
        <li>
          <strong><code>parsePayload</code> 위치의 CFI</strong>
          <dl>
            <dt>스택 기준 주소</dt><dd><code>CFA = SP + 32 = 0x1020</code></dd>
            <dt>복귀 주소</dt><dd><code>[CFA − 8] = [0x1018]</code>에서 <code>decodeMessage</code> 주소를 읽음</dd>
          </dl>
        </li>
        <li>
          <strong><code>decodeMessage</code> 위치의 CFI</strong>
          <p>이 예에서 복원한 호출자의 SP인 <code>0x1020</code>을 사용합니다.</p>
          <dl>
            <dt>스택 기준 주소</dt><dd><code>CFA = SP + 48 = 0x1050</code></dd>
            <dt>복귀 주소</dt><dd><code>[CFA − 8] = [0x1048]</code>에서 <code>handleRequest</code> 주소를 읽음</dd>
          </dl>
        </li>
      </ol>
    </div>
  </div>
  <div class="unwind-result">
    <strong>복원 순서</strong>
    <code>parsePayload</code> <span aria-hidden="true">→</span>
    <code>decodeMessage</code> <span aria-hidden="true">→</span> <code>handleRequest</code>
  </div>
  <figcaption>
    AArch64 학습용 예시. 대괄호는 그 주소에 저장된 값을 뜻하며, 주소와 CFI 규칙은 이 샘플의 가정입니다.
    CFI(Call Frame Information)는 호출자 상태를 복원하는 규칙이고, CFA(Canonical Frame Address)는 그 규칙이 사용하는 스택 기준 주소입니다.
    <a href="https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst#the-frame-pointer">Arm 프레임 레코드 규약</a> ·
    <a href="https://dwarfstd.org/doc/DWARF5.pdf#page=189">DWARF 5 §6.4</a>
  </figcaption>
</figure>'''


def render_reference(reference):
    parts = []
    for paragraph in reference.split('\n\n'):
        if not paragraph.strip():
            continue
        items = []
        for line in paragraph.splitlines():
            if line.startswith('• '):
                items.append(f'<li>{escape(line[2:])}</li>')
                continue
            if items:
                parts.append('<ul>' + ''.join(items) + '</ul>')
                items.clear()
            if line.startswith('simpleperf stat '):
                parts.append(f'<pre><code>{escape(line)}</code></pre>')
            else:
                parts.append(f'<p>{escape(line)}</p>')
        if items:
            parts.append('<ul>' + ''.join(items) + '</ul>')
    return ''.join(parts)


def render_guide(slides, presenter_pages, css, js):
    assert len(slides) == len(presenter_pages), 'Each slide needs a script and study entry'
    talk_title = escape(slides[0]['title'])
    articles = []
    for number, (slide, page) in enumerate(zip(slides, presenter_pages), 1):
        script, explanation, question, answer = map(escape, page)
        title = escape(slide['title'])
        figure = '\n  ' + slide['guide_figure'] if slide['guide_figure'] else ''
        reference = render_reference(slide['reference'])
        examples = ''.join(re.findall(r'<pre><code>.*?</code></pre>', slide['body'], flags=re.S))
        if reference or examples:
            detail = f'<details><summary>명령과 개념 더 보기</summary>{examples}{reference}</details>'
        else:
            detail = ''
        sources = f'<p class="sources">참고 자료　{slide["source"]}</p>' if slide['source'] else ''
        if number == len(slides):
            sources = '<div class="resources">' + re.sub(r'<p class="support">.*?</p>', '', slide['body']) + '</div>'
        articles.append(f'''<article id="slide-{number}" aria-labelledby="heading-{number}">
  <header class="article-header"><h2 id="heading-{number}"><span class="page-number">{number:02d}</span> {title}</h2>
  <a href="index.html#slide-{number}">슬라이드 보기</a></header>
  <p>{explanation}</p>{figure}
  {detail}
  <details><summary>{question}</summary><p>{answer}</p></details>
  <div class="script"><h3 tabindex="-1">발표 대본</h3><p>{script}</p></div>
  {sources}
</article>''')

    toc = []
    for group, start, end in GROUPS:
        links = ''.join(
            f'<li><a href="#slide-{n}"><span>{n:02d}</span> {escape(slides[n-1]["title"].removeprefix(group + ": "))}</a></li>'
            for n in range(start, end + 1)
        )
        toc.append(f'<section><h3>{group}</h3><ul>{links}</ul></section>')

    return f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="robots" content="noindex,nofollow,noimageindex">
  <title>발표자용 공부자료 | {talk_title}</title>
  <style>{css}</style>
</head>
<body id="top">
  <a class="skip" href="#contents">페이지별 해설로 이동</a>
  <div class="layout">
    <header class="intro">
      <h1>발표자용 공부자료</h1>
      <p>{talk_title}</p>
      <a href="index.html">발표 슬라이드 열기</a>
      <button id="guide-fullscreen" type="button" aria-keyshortcuts="F" hidden>전체 화면</button>
      <p class="shortcut-guide"><kbd>F</kbd> 전체 화면 · <kbd>N</kbd> 현재 장의 발표 대본 · <kbd>O</kbd> 목차 접기/펼치기</p>
    </header>
    <details class="toc" open>
      <summary>목차</summary>
      <nav aria-label="슬라이드 목차">
        {''.join(toc)}
      </nav>
    </details>
    <main id="contents" aria-label="페이지별 해설">
      {''.join(articles)}
      <p class="back"><a href="#top">목차로 돌아가기</a></p>
    </main>
  </div>
  <div id="shortcut-status" role="status"></div>
  <script>{js}</script>
</body>
</html>'''
