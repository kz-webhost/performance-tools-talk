"""Render the presenter study guide alongside the deck."""

from html import escape
import re


GROUPS = (
    ('시작과 도구 선택', 1, 5),
    ('simpleperf', 6, 8),
    ('ftrace', 9, 11),
    ('bpftrace', 12, 14),
    ('웹페이지 시연과 첫 사용', 15, 16),
    ('정리와 부록', 17, 20),
)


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


def render_guide(slides, presenter_pages, css):
    assert len(slides) == len(presenter_pages), 'Each slide needs a script and study entry'
    talk_title = escape(slides[0]['title'])
    articles = []
    for number, (slide, page) in enumerate(zip(slides, presenter_pages), 1):
        script, explanation, question, answer = map(escape, page)
        title = escape(slide['title'])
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
  <p>{explanation}</p>
  {detail}
  <details><summary>{question}</summary><p>{answer}</p></details>
  <div class="script"><h3>발표 대본</h3><p>{script}</p></div>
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
    </header>
    <nav aria-labelledby="toc-title">
      <h2 id="toc-title">슬라이드 목차</h2>
      {''.join(toc)}
    </nav>
    <main id="contents" aria-label="페이지별 해설">
      {''.join(articles)}
      <p class="back"><a href="#top">목차로 돌아가기</a></p>
    </main>
  </div>
</body>
</html>'''
