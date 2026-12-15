#!/usr/bin/env python3
"""Generate an offline-ready Korean presentation. No external assets."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
slides = []

def add(title, section, start, end, body, notes, kind='', source=''):
    slides.append(dict(title=title, section=section, start=start, end=end,
                       body=body, notes=notes, kind=kind, source=source))

def code(text):
    return '<pre><code>' + escape(text.strip()) + '</code></pre>'

def blank(key, label, hint, tall=False):
    return f'''<div class="slot-wrap {'tall' if tall else ''}"><span class="slot-label">{label}</span>
      <div class="draft-slot" data-key="{key}" data-hint="{hint}" aria-label="{label}"></div>
      <button class="image-insert" data-slot="{key}" type="button">이미지 넣기</button></div>'''

SP='https://android.googlesource.com/platform/system/extras/+/refs/heads/main/simpleperf/doc/executable_commands_reference.md'
FT='https://docs.kernel.org/trace/ftrace.html'
EV='https://docs.kernel.org/trace/events.html'
BT='https://bpftrace.org/docs/release_024/language'
BC='https://bpftrace.org/docs/release_024/cli'
BS='https://bpftrace.org/docs/release_024/stdlib'

add('느린 이유를 찾는 세 가지 시선', '시작', 0, 60, '''
<div class="cover-copy"><p class="lead">bpftrace · simpleperf · ftrace</p>
<h1>느린 이유를 찾는<br>세 가지 시선</h1>
<p class="subtitle">도구의 선택부터 웹페이지 활용까지</p></div>
<div class="cover-tracks" aria-label="세 도구의 관측 방식">
 <div class="cover-track sp"><b>simpleperf</b><div class="sample-dots">▏ ▏ ▏ ▏ ▏ ▏ ▏ ▏</div><span>어디에 집중됐나</span></div>
 <div class="cover-track ft"><b>ftrace</b><div class="event-track"><i></i><i></i><i></i><i></i></div><span>어떤 순서로 일어났나</span></div>
 <div class="cover-track bt"><b>bpftrace</b><div class="map-bars"><i></i><i></i><i></i></div><span>무엇을 따로 측정할까</span></div>
</div><p class="cover-foot">30분 / 개념 · 기본 사용법 · 웹페이지 시연</p>''',
'''오늘 목표는 세 도구의 모든 옵션을 외우는 것이 아닙니다. 성능 문제를 만났을 때 어떤 질문을 하고, 어떤 도구를 골라 첫 측정을 시작할지 공유하려고 합니다. 마지막에는 이 과정을 쉽게 실행하도록 감싼 웹페이지를 소개합니다. 청중이 Linux/Android 기본 개념은 알고 있지만 성능 도구는 처음 접할 수 있다고 가정합니다.''', 'cover')

add('“느리다”를 측정 가능한 질문으로', '시작', 60, 120, '''
<p class="lead">같은 증상이어도 필요한 증거는 다릅니다.</p>
<div class="question-stack">
 <div><span class="tool sp">simpleperf</span><p>CPU에서 <strong>어떤 코드</strong>를 많이 실행했을까?</p></div>
 <div><span class="tool ft">ftrace</span><p>스레드가 <strong>언제 실행되고 멈췄을까?</strong></p></div>
 <div><span class="tool bt">bpftrace</span><p>특정 이벤트가 <strong>누구에게, 얼마나</strong> 발생할까?</p></div>
</div><div class="takeaway">먼저 질문을 정하고, 그 질문에 필요한 데이터를 수집합니다.</div>''',
'''예를 들어 버튼 반응이 늦다는 증상만으로 CPU 병목인지, 실행을 기다리는지, 특정 요청이 반복되는지 알 수 없습니다. 세 질문은 시작점을 정하기 위한 구분이며 도구 기능의 절대적인 경계가 아닙니다. 래핑 웹페이지도 질문과 결과를 연결하는 흐름으로 소개합니다.''')

add('오늘의 30분', '도구 선택', 120, 180, '''
<div class="agenda">
 <div style="--part:2"><b>도입</b><span>0–2분</span></div>
 <div style="--part:3"><b>선택 기준</b><span>2–5분</span></div>
 <div class="sp" style="--part:4"><b>simpleperf</b><span>5–9분</span></div>
 <div class="ft" style="--part:4"><b>ftrace</b><span>9–13분</span></div>
 <div class="bt" style="--part:4"><b>bpftrace</b><span>13–17분</span></div>
 <div style="--part:8"><b>웹 시연</b><span>17–25분</span></div>
 <div style="--part:2"><b>첫 사용·정리</b><span>25–27분</span></div>
 <div style="--part:3"><b>질문</b><span>27–30분</span></div>
</div>
<div class="three-goals"><p><b>고르기</b><span>내 질문에 맞는 도구</span></p><p><b>실행하기</b><span>최소 설정과 수집</span></p><p><b>읽기</b><span>결과가 말하는 것과 한계</span></p></div>
<div class="takeaway">발표가 끝나면, 자기 문제로 첫 측정을 시작할 수 있게.</div>''',
'''질의응답을 포함한 30분입니다. 각 도구는 4분씩 설명하고, 개념·실행·해석에 집중합니다. 웹 시연은 대표 문제 하나로 끝까지 진행합니다. 부록은 시간에 포함하지 않으며 질문이 나올 때만 사용합니다.''')

add('질문으로 고르는 도구', '도구 선택', 180, 240, '''
<table class="choice-table"><thead><tr><th>이 질문이라면</th><th>먼저 볼 도구</th><th>주로 읽을 결과</th></tr></thead><tbody>
<tr><td>CPU를 쓰는 코드가 궁금하다</td><td class="sp"><b>simpleperf</b></td><td>샘플 비중 · 호출 경로</td></tr>
<tr><td>실행·대기의 순서가 궁금하다</td><td class="ft"><b>ftrace</b></td><td>이벤트 시각 · 스레드 전환</td></tr>
<tr><td>조건별로 직접 세고 싶다</td><td class="bt"><b>bpftrace</b></td><td>횟수 · 합계 · 분포</td></tr>
</tbody></table><p class="support">기능에는 겹치는 부분이 있습니다. 반드시 이 순서로 사용할 필요는 없습니다.</p>
<div class="takeaway">“어떤 툴이 더 좋은가?”보다 “어떤 증거가 필요한가?”</div>''',
'''발표 핵심 · 1분
“CPU에서 많이 실행한 경로는 simpleperf, 실행과 대기의 순서는 ftrace, 특정 조건의 집계는 bpftrace부터 봅니다. CPU 스택은 simpleperf와 bpftrace 모두 관측할 수 있습니다. 이 표는 기능의 경계가 아니라 첫 도구를 고르는 기준입니다.”

아래는 질문 대응용 참고입니다. 본 발표에서는 겹치는 기능의 예를 1~2개만 설명합니다.
이 표는 “이 질문에 보통 무엇부터 쓰면 편한가”를 보여주는 입문용 선택 기준입니다. 각 도구만 할 수 있는 기능을 나눈 표는 아닙니다.

무엇이 겹치나요?

1. CPU 사용이 집중된 호출 경로: simpleperf ↔ bpftrace
simpleperf는 실행 위치와 호출 스택을 샘플링해 비중을 보여줍니다. bpftrace도 profile 프로브로 주기적으로 샘플링하고 ustack(사용자 스택) 또는 kstack(커널 스택)을 키로 집계할 수 있습니다. 즉 “어떤 경로가 자주 실행됐나”는 둘 다 조사할 수 있습니다. 다만 simpleperf의 CPU 사이클 샘플과 bpftrace의 주기 샘플은 이벤트·주기·스택 복원 방식이 다를 수 있으므로 같은 비율이 나오는 것은 아닙니다. 처음부터 CPU 프로파일과 보고서가 필요하면 simpleperf, 특정 조건을 결합한 맞춤 집계가 필요하면 bpftrace가 출발점입니다.

2. 스케줄링 이벤트: ftrace ↔ bpftrace
ftrace로 sched_switch와 sched_wakeup의 시각·필드를 기록할 수 있고, bpftrace도 같은 커널 tracepoint에 붙어 그 필드를 읽을 수 있습니다. 예를 들어 특정 TID의 전환을 시간순으로 보고 싶으면 ftrace가 편하고, 스레드별 전환 횟수나 조건별 분포를 직접 만들고 싶으면 bpftrace로 집계할 수 있습니다. bpftrace도 이벤트를 출력할 수 있으므로 “ftrace만 사건을 기록한다”는 구분은 아닙니다.

3. CPU 밖에서 보낸 시간: simpleperf ↔ ftrace ↔ bpftrace
simpleperf에는 --trace-offcpu가 있어 sched_switch 등을 이용해 off-CPU 시간과 호출 경로를 함께 분석할 수 있습니다. 이 옵션은 CPU에서 실행되지 않은 시간을 보는 기능이며, 지원 커널과 권한이 필요하고 cpu-clock 또는 task-clock 이벤트를 사용합니다. ftrace의 전환 기록으로도 CPU에서 내려간 시점과 다시 실행된 시점을 연결할 수 있고, bpftrace에서도 같은 이벤트를 TID별로 연결해 시간을 집계할 수 있습니다. 다만 잠든 시간과 깨워진 뒤 실행을 기다린 시간을 나누려면 wakeup과 상태 등 추가 증거가 필요합니다. 따라서 simpleperf는 CPU 실행만, ftrace만 대기를 본다는 뜻이 아닙니다.

4. 커널 함수의 진입-복귀 시간: ftrace ↔ bpftrace
ftrace의 function_graph로 커널 함수 호출 흐름과 소요 시간을 볼 수 있습니다. bpftrace도 커널 함수 진입과 복귀 프로브에서 시각을 저장·연결해 지연을 집계할 수 있습니다. ftrace는 중첩 호출 흐름, bpftrace는 특정 조건의 횟수·지연 분포를 조사하는 시작점으로 설명합니다. 두 방식의 측정 경계와 스케줄링 시간 포함 설정이 다를 수 있으므로 결과를 곧바로 같은 CPU 시간으로 비교하지 않습니다.

발표에서 말할 핵심
“CPU 스택은 simpleperf와 bpftrace, 스케줄링 이벤트는 ftrace와 bpftrace에서 볼 수 있고, simpleperf도 off-CPU 분석을 지원합니다. 관측 대상이 겹쳐도 수집 방식과 결과 모양이 달라서, 필요한 증거를 가장 쉽게 얻는 도구부터 고릅니다.”
1분 안에는 1번과 2번을 예로 들고, 3번과 4번은 질문에 답할 때 참고합니다. 지원 범위는 실제 기기·커널·도구 버전으로 확인합니다.''', source=f'<a href="{SP}">simpleperf</a> · <a href="{FT}">ftrace</a> · <a href="{BT}">bpftrace</a>')

add('샘플링은 분포를, 추적은 사건을 봅니다', '도구 선택', 240, 300, '''
<div class="compare-rows">
 <div><div><h3>샘플링</h3><p>간헐적으로 실행 위치와<br>호출 스택을 기록</p></div><div class="sampling-figure"><div class="execution"><span>A 함수</span><span>B 함수</span><span>A 함수</span></div><div class="ticks">↓　 ↓　 ↓　 ↓　 ↓　 ↓　 ↓　 ↓</div><p>관측된 분포로 자주 보이는 코드를 찾기</p></div></div>
 <div><div><h3>이벤트 추적</h3><p>선택한 이벤트가 발생할 때<br>시각과 값을 기록</p></div><div class="tracing-figure"><div class="event-line"><span>진입</span><span>전환</span><span>복귀</span></div><p>무슨 일이 언제 일어났는지 연결하기</p></div></div>
</div><div class="takeaway">샘플에 없었다고 미실행은 아닙니다. 추적도 유실·범위를 확인해야 합니다.</div>''',
'''샘플링은 매 함수 호출을 기록하지 않습니다. 수집 이벤트와 주기에 따라 일부 실행 위치를 관측합니다. 추적은 선택한 사건을 기록하므로 순서와 간격을 보기 좋지만 필터 바깥의 사건은 보이지 않고 버퍼 유실도 가능합니다. 샘플링은 항상 저비용, 추적은 항상 고비용처럼 단정하지 않습니다.''', source=f'<a href="{SP}">simpleperf 수집 방식</a> · <a href="{EV}">Event tracing</a>')

add('simpleperf: CPU 사용의 집중점을 찾기', 'simpleperf', 300, 360, '''
<p class="lead">stat은 이벤트 총량, record는 실행 위치·호출 스택을 봅니다.</p>
<div class="flow"><div><b>대상 선택</b><span>프로세스 / 스레드</span></div><i>→</i><div><b>record</b><span>perf.data 저장</span></div><i>→</i><div><b>report</b><span>함수 · 호출 경로</span></div></div>
<div class="split"><div><h3>이럴 때 시작합니다</h3><p>CPU 사용량이 높은 동작<br>반복 계산·복사·파싱의 후보 찾기</p></div><div><h3>처음 볼 세 가지</h3><p>대상과 재현 구간이 맞는가?<br>심볼·스택이 읽히는가?<br>어떤 경로의 비중이 큰가?</p></div></div>
<div class="takeaway">큰 비중의 호출 경로는 추가 조사할 후보입니다.</div>''',
'''발표 핵심 · 1분
“stat은 측정 구간의 이벤트 총량을 요약하고, record는 어느 코드를 실행했는지 샘플로 남깁니다. 예를 들어 CPU 사이클이 얼마나 발생했는지는 stat, 어느 함수·호출 경로에 집중됐는지는 record로 봅니다. report는 record가 저장한 파일을 읽어 보여줍니다. 오늘은 record → report 흐름에 집중합니다.”

stat과 record의 차이 · 질문 대응용 참고
• stat: 대상이 실행되는 동안 선택한 이벤트의 카운터를 읽어 총량과 비율을 요약합니다. cpu-cycles(발생한 CPU 사이클 수), instructions(실행한 명령어 수), task-clock(CPU에서 실행한 시간) 등이 예입니다. 기본 동작으로는 실행 위치·호출 스택 샘플을 남기지 않으므로 어떤 함수에서 많이 발생했는지 알 수 없습니다.
• record: 이벤트가 일정량 발생할 때 등의 조건으로 실행 위치(프로그램 카운터)와 시각 등을 샘플로 기록합니다. --call-graph fp를 추가하면 FP 방식의 호출 스택도 수집합니다. 결과를 perf.data 같은 프로파일 파일에 저장하고 report로 함수·호출 경로별 비중을 분석합니다. 모든 함수 호출을 기록하는 것은 아닙니다.
• report: 저장된 record 결과를 읽는 명령이며 새로 측정하지 않습니다. stat의 화면 요약을 report에 넣어 함수별 보고서로 바꿀 수는 없습니다.

stat 명령 예시
simpleperf stat -p 1234 -e cpu-cycles --duration 10
-p 1234는 대상 프로세스, -e cpu-cycles는 셀 이벤트, --duration 10은 10초의 측정 구간입니다. record도 같은 -p·-e·--duration 옵션을 사용할 수 있지만, stat은 총량을 세고 record는 실행 위치를 샘플링한다는 수집 목적이 다릅니다.
교육용 예로 stat의 “CPU 사이클 10억 회”는 총량이고, record 보고서의 “parsePayload 비중 52%”는 선택 이벤트의 샘플 가중치가 그 함수에 얼마나 귀속됐는지를 나타냅니다. 두 숫자는 단위와 질문이 다릅니다. 실제 실행 결과가 아닙니다.
stat을 먼저 실행해야 record를 쓸 수 있는 것은 아닙니다. 필요한 질문에 맞게 선택합니다.

용어와 해석
simpleperf는 Android 앱과 네이티브 프로세스에 사용하는 CPU 프로파일러입니다. 호출 스택은 현재 함수까지 어떤 함수들을 거쳐 왔는지 나타내는 경로입니다. 프로파일링은 카운터나 샘플로 자원 사용을 조사하는 작업입니다. 높은 함수 비중이 곧 불필요한 코드라는 뜻은 아닙니다. 필요한 계산일 수 있으므로 원래 기능과 연결해 해석합니다. 이벤트 지원·권한·카운터 공유와 샘플 유실 여부는 실제 환경에서 확인합니다.''', 'tool-slide sp-slide', f'<a href="https://android.googlesource.com/platform/system/extras/+/main/simpleperf/doc/">simpleperf 소개</a> · <a href="{SP}">stat / record / report</a>')

add('simpleperf: 대상 · 시간 · 스택', 'simpleperf', 360, 450, '''
<p class="support">Android 기기 셸 예시 · PID 1234는 실제 대상의 PID로 바꿉니다.</p>
'''+code('''simpleperf record -p 1234 --call-graph fp --duration 10 -o perf.data
simpleperf report -g -i perf.data''')+'''
<div class="option-row" style="grid-template-columns:1fr 1.4fr 1.15fr 1.15fr 1.4fr;gap:20px"><p><code>-p 1234</code><span>수집할 프로세스</span></p><p><code>--call-graph fp</code><span>FP로 호출 스택 수집</span></p><p><code>--duration 10</code><span>10초 동안 측정</span></p><p><code>-o perf.data</code><span>수집 결과 저장</span></p><p><code>-g / -i perf.data</code><span>경로 표시 / 입력 파일</span></p></div>
<div class="callout"><b>FP는 연결을 따라가고, DWARF는 복원 규칙을 읽습니다.</b><p>FP는 대체로 수집 부담이 작지만, 대상 코드에 프레임 포인터가 보존되어야 합니다.</p></div>
<div class="takeaway">수집하는 10초 동안 느린 동작을 재현한 뒤, report로 함수별 비중과 호출 경로를 확인합니다.</div>''',
'''발표 핵심 · 1분 30초
“PID 1234를 대상으로 10초 동안 재현하며 FP 방식으로 호출 스택을 수집합니다. -o로 저장한 perf.data를 report의 -i로 읽습니다. report -g는 이미 수집한 호출 경로를 보여주는 옵션이며 수집 방식을 바꾸지 않습니다. FP는 수집 부담이 작지만 코드에 프레임 포인터가 보존되어야 합니다.”
옵션 5칸을 짚은 뒤 다음 장의 결과 해석으로 넘어갑니다. 아래 FP/DWARF와 환경 설명은 질문 대응용 참고입니다.

명령의 흐름
record로 수집한 뒤 report가 그 파일을 읽어 보고서를 만듭니다. report는 새로 수집하는 명령이 아닙니다.

옵션 설명
• -p 1234: 수집 대상 프로세스의 PID를 지정합니다. 1234는 실제 값으로 바꿉니다.
• --call-graph fp: 프레임 포인터(Frame Pointer, FP) 방식으로 호출 스택을 수집합니다. FP는 현재 함수의 스택 프레임을 가리키는 기준 포인터입니다. 프레임에 저장된 이전 FP와 복귀 주소를 따라 호출 경로를 복원합니다. fp는 수집 방식의 값입니다.
• --duration 10: 수집 시간을 초 단위로 지정합니다. 수집 중 10초 안에 문제 동작을 재현합니다.
• record의 -o perf.data: 수집 결과를 쓸 출력 파일입니다. 텍스트 보고서가 아니라 프로파일 데이터 파일입니다.
• report의 -i perf.data: 읽어 분석할 입력 파일을 지정합니다. 바로 위 record가 저장한 파일을 읽습니다.
• report의 -g: 수집해 둔 호출 경로를 보고서에 표시합니다. 마지막 칸은 report의 -g와 -i를 순서대로 설명하며, 슬래시는 두 설명을 나누는 기호로 명령에 입력하지 않습니다.
• 이 예제에서 -o와 -i를 생략하면 둘 다 현재 작업 디렉터리의 perf.data를 기본으로 사용합니다. 파일명을 바꾸었다면 두 명령에서 같은 경로를 지정해야 합니다.

FP와 DWARF의 차이
• FP: 프레임의 연결을 따라가기 때문에 대체로 수집 비용이 낮습니다. 대상 함수와 라이브러리가 유효한 프레임 포인터 연결을 유지해야 하며, 중간에 생략된 코드가 있으면 호출 경로가 짧아지거나 끊길 수 있습니다.
• DWARF: 샘플의 레지스터와 복사한 스택 데이터에 실행 파일의 언와인드 정보(CFI: 이전 프레임의 레지스터를 복원하는 규칙)를 적용합니다. FP가 생략된 코드도 규칙이 있으면 복원할 수 있지만, 대체로 수집·복원 부담이 더 큽니다. 복원 정보가 없거나 수집 스택이 잘리면 DWARF도 실패할 수 있습니다.
• simpleperf record의 -g는 --call-graph dwarf와 같은 선택입니다. 오늘 사용하는 것은 --call-graph fp이므로 -g를 대신 쓰지 않습니다.
• 반면 simpleperf report -g는 수집된 호출 경로를 보고서에 표시하는 옵션입니다. report -g -i perf.data로 FP 수집 결과를 호출 경로 형태로 볼 수 있으며, 이 -g가 수집 방식을 DWARF로 바꾸는 것은 아닙니다.
• FP 방식도 함수 이름을 표시하려면 심볼 정보가 필요합니다. 스택을 주소로 복원하는 작업과 주소에 함수 이름을 붙이는 작업을 구분합니다.
• FP 보존 여부는 대상 바이너리의 빌드 설정에서 확인합니다. -fno-omit-frame-pointer는 프레임 포인터 생략을 억제하는 컴파일 옵션입니다. 라이브러리와 대상 아키텍처의 leaf 함수(다른 함수를 호출하지 않는 함수) 설정도 따로 확인해야 하며, 이 옵션 하나로 모든 프레임 보존을 보장하지는 않습니다.
• DWARF에 필요한 언와인드 정보는 .eh_frame 등에 남을 수 있습니다. 소스 줄 번호까지 포함한 모든 디버그 정보가 반드시 필요하다는 뜻은 아닙니다.
• ARM64 네이티브 코드처럼 FP 연결이 유지되는 대상에서 FP는 유용합니다. Java/ART나 32비트 ARM/Thumb에서는 같은 수준의 복원을 가정하지 않습니다. 인라인·꼬리 호출로 물리 프레임이 없는 호출까지 모두 보인다고 약속하지 않습니다.
• ART는 Android Runtime입니다. 인라인은 함수 본문을 호출 위치에 합치는 최적화이며, 꼬리 호출 최적화는 함수 끝의 호출에서 기존 프레임을 재사용할 수 있습니다. 그래서 소스의 논리적 호출과 실제 스택 프레임이 항상 일치하지는 않습니다.

실행 환경
Android 기기 셸 예시입니다. 대상에 대한 권한과 쓰기 가능한 작업 디렉터리가 필요합니다. 호출 스택과 이벤트 지원은 기기에서 확인합니다. 비루팅 앱은 debuggable/profileable 설정과 --app(앱 패키지명으로 대상 지정) 또는 app_profiler.py(앱 수집을 돕는 스크립트) 흐름을 따릅니다. 이 자료는 macOS에서 제작했으며 실제 Android 수집 결과가 아닙니다.''', 'tool-slide sp-slide', f'<a href="{SP}">record / report / 권한</a> · <a href="https://android.googlesource.com/platform/system/extras/+/refs/heads/main/simpleperf/doc/README.md#comparing-dwarf-based-and-stack-frame-based-call-graphs">FP / DWARF 비교</a> · <a href="https://clang.llvm.org/docs/ClangCommandLineReference.html#cmdoption-clang-fomit-frame-pointer">FP 보존 빌드 옵션</a>')

add('simpleperf: 비중을 읽고 경로를 좁히기', 'simpleperf', 450, 540, '''
<div class="split result-split"><div><p class="example-tag">교육용 수치 · 실제 측정 결과 아님</p><h3>자기 함수에 귀속된 비중</h3><div class="bar-chart"><div><span>parsePayload</span><i style="--w:52%"></i><b>52%</b></div><div><span>copyBuffer</span><i style="--w:28%"></i><b>28%</b></div><div><span>그 외</span><i style="--w:20%"></i><b>20%</b></div></div></div>
<div><h3>호출 경로와 함께 보기</h3><div class="call-tree">handleRequest<br>　└ decodeMessage<br>　　 └ <strong>parsePayload</strong></div><p>왜 자주 호출되는가?<br>입력 크기·중복 작업과 관련 있는가?</p></div></div>
<div class="callout"><b>52% ≠ 한 번 호출에 52ms</b><p>선택한 이벤트의 샘플 가중치 비중입니다. 자식 포함 비중과 자기 함수 비중도 구분합니다.</p></div>''',
'''수치는 이해를 돕기 위해 만든 값이며 원시 simpleperf 출력이 아닙니다. 여기의 막대는 자기 함수 기준의 교육용 분포입니다.

결과 용어
• 자기 함수 비중(Self): 샘플의 실행 위치가 해당 함수 자체에 있는 비중입니다.
• 자식 포함 비중(Children): 그 함수가 호출한 하위 경로까지 포함한 비중입니다. 같은 샘플이 상위와 하위 함수에 함께 귀속될 수 있어 여러 행을 더해 100%라고 계산하면 안 됩니다.
• 호출 스택: 해당 실행 위치까지 어떤 함수를 거쳐 왔는지 나타내는 경로입니다. 위 도해에서는 handleRequest → decodeMessage → parsePayload입니다.
• 이벤트 period: 한 샘플이 대표하는 이벤트 발생량으로, 보고서 비중을 계산할 때 가중치로 쓰일 수 있습니다. 단순 샘플 개수의 비율과 항상 같지는 않습니다.
• 기본 cpu-cycles는 CPU 사이클을 관측하는 이벤트이므로 비중을 개별 호출의 밀리초나 전체 응답 시간으로 바로 바꿀 수 없습니다.''', 'tool-slide sp-slide', f'<a href="{SP}">report와 샘플</a>')

add('ftrace: 커널에서 일어난 순서를 보기', 'ftrace', 540, 600, '''
<p class="lead">커널 추적 프레임워크. 오늘은 스케줄링 이벤트부터 봅니다.</p>
<div class="two-modes"><div><h3>이벤트 추적</h3><p><code>sched_switch</code><br><code>sched_wakeup</code></p><span>실행 전환 · 깨움의 시점</span></div><div><h3>함수 추적</h3><p><code>function</code><br><code>function_graph</code></p><span>커널 함수 진입 · 호출 흐름</span></div></div>
<div class="flow compact"><div><b>관측 범위</b><span>이벤트 / 필터</span></div><i>→</i><div><b>수집</b><span>tracefs 버퍼</span></div><i>→</i><div><b>시간순 해석</b><span>시각 / CPU / TID</span></div></div>
<div class="takeaway">“무엇이 느렸나?”를 실행·대기 구간으로 나눠봅니다.</div>''',
'''이름은 function tracer지만 ftrace는 함수 추적만을 뜻하지 않습니다. 커널에 준비된 이벤트도 추적할 수 있습니다.

화면의 용어
• sched_switch: 한 스레드에서 다른 스레드로 CPU 실행을 전환하는 이벤트입니다.
• sched_wakeup: 스레드를 실행 가능한 상태로 깨우는 이벤트입니다. 깨워졌다고 즉시 CPU를 받는 것은 아닙니다.
• function: 선택한 커널 함수의 진입을 추적합니다.
• function_graph: 커널 함수의 진입과 복귀를 추적해 중첩 호출 흐름과 소요 시간을 봅니다.
• tracefs: 설정과 결과를 파일처럼 읽고 쓰는 인터페이스입니다. 일반적으로 /sys/kernel/tracing에서 접근합니다.
• TID: 개별 스레드의 식별자입니다. 프로세스 전체를 나타내는 PID와 구분합니다.

함수 추적과 이벤트 추적은 다른 설정이며 오늘의 명령 예시는 이벤트로 한정합니다. Android에서는 커널 설정과 권한, SELinux 정책에 따라 직접 접근이 제한될 수 있습니다.''', 'tool-slide ft-slide', f'<a href="{FT}">ftrace</a> · <a href="{EV}">이벤트 추적</a>')

add('ftrace: 켜기 전에 범위를 제한하기', 'ftrace', 600, 690, '''
<p class="support">Linux root 셸 예시 · tracefs 마운트 필요 · 1234는 대상 <b>TID</b> · 새 인스턴스 이름 사용</p>
<div class="split code-split"><div><h3>별도 인스턴스와 필터</h3>'''+code('''cd /sys/kernel/tracing
mkdir instances/talk-demo
cd instances/talk-demo
E=events/sched
echo 0 > tracing_on
echo global > trace_clock
echo 'prev_pid == 1234 || next_pid == 1234' \\
  > "$E/sched_switch/filter"
echo 'pid == 1234' > "$E/sched_wakeup/filter"
echo 1 > "$E/sched_switch/enable"
echo 1 > "$E/sched_wakeup/enable"''')+'''</div><div><h3>짧게 수집하고 정리</h3>'''+code('''echo 1 > tracing_on
sleep 3  # 이 동안 다른 터미널에서 재현
echo 0 > tracing_on
cat trace
echo 0 > "$E/sched_switch/enable"
echo 0 > "$E/sched_wakeup/enable"
cd ../..
rmdir instances/talk-demo''')+'''</div></div>
<div class="takeaway">같은 스레드의 switch와 wakeup을 모아, 다음 장에서 시간 구간을 나눕니다.</div>''',
'''발표 핵심 · 1분 30초
“새 인스턴스에서 대상 TID의 전환과 깨움만 수집합니다. switch의 필터는 prev_pid/next_pid, wakeup의 필터는 pid입니다. 기록을 켠 동안 문제를 재현하고, 끈 뒤 trace를 읽습니다. 수집 후에는 두 이벤트도 해제합니다.”
발표에서는 필터 두 줄과 tracing_on의 1/0만 짚고, 나머지는 준비·정리 과정이라고 설명합니다. 긴 명령을 현장에서 타이핑하지 않습니다. 아래는 질문 대응용 참고입니다.

Linux root 셸에서 사용하는 교육용 예제이며 실제 실행 결과가 아닙니다. 기존 talk-demo 인스턴스가 있으면 다른 새 이름을 사용합니다.

셸 표기
• cd는 작업 디렉터리를 바꾸고, mkdir는 추적 인스턴스를 만들며, 마지막 rmdir는 이 인스턴스를 제거합니다. cd ../..는 두 단계 위인 /sys/kernel/tracing으로 돌아갑니다.
• echo 값 > 파일은 값을 제어 파일에 쓰는 명령입니다. >는 셸의 출력 리디렉션이고, cat trace는 결과를 읽어 화면에 출력합니다.
• 줄 끝의 역슬래시는 긴 명령을 다음 줄로 이어 쓰는 표기입니다. 따옴표는 필터 전체를 하나의 문자열로 전달합니다.
• E=events/sched는 반복되는 상대 경로를 E라는 셸 변수에 저장합니다. $E가 그 값으로 바뀌므로 "$E/sched_wakeup/filter"는 events/sched/sched_wakeup/filter입니다. 두 코드 블록은 같은 셸에서 순서대로 실행합니다.

설정과 정리
• instances/talk-demo: 전역 추적 설정과 구분한 별도 버퍼·설정 공간입니다.
• echo global > trace_clock: CPU 사이에서 비교 가능한 global 시계를 선택합니다. trace_clock 파일에 global이 지원되는지 확인하고 사용합니다. 서로 다른 CPU의 시각을 연결할 때 시계 기준이 맞아야 합니다.
• tracing_on의 1/0: 이 인스턴스 버퍼에 기록 시작/중지. 0만 써서는 이벤트 계측까지 해제되지 않습니다.
• events/sched/sched_switch/filter: 이 이벤트에 적용할 필터입니다. prev_pid는 실행에서 내려오는 스레드, next_pid는 새로 실행되는 스레드의 TID입니다.
• ==는 같은 값인지 비교하고 ||는 둘 중 하나라도 참이면 선택한다는 뜻입니다. 1234가 전환의 어느 쪽에 있든 기록합니다. common_pid만 필터링하면 원하는 전환의 한쪽을 놓칠 수 있습니다.
• sched_wakeup/filter의 pid는 깨워지는 대상 스레드의 TID입니다. 이벤트를 발생시킨 스레드의 common_pid와 다릅니다. 대상은 이미 존재하는 스레드라고 가정합니다. 새 스레드 생성까지 조사하려면 sched_wakeup_new 등도 별도 검토합니다.
• enable의 1/0: 해당 이벤트의 활성화/해제입니다. 수집 후 0을 써 계측을 해제하고 인스턴스를 정리합니다.
• sleep 3은 수집 셸이 3초 기다리는 동안 다른 터미널에서 재현할 시간을 줍니다. 대상 스레드를 3초 재우는 명령이 아닙니다.
중간 명령이 실패하면 지원 여부와 권한을 확인한 후 진행합니다.''', 'tool-slide ft-slide ftrace-command', f'<a href="{EV}">이벤트 필터</a> · <a href="{FT}">인스턴스 / 시계 / tracing_on</a>')

add('ftrace: 기다린 시간을 더 나눠보기', 'ftrace', 690, 780, '''
<p class="example-tag">교육용 가정: 같은 스레드가 잠든 뒤 깨워짐 · 공통 시계 사용</p>
<div class="schedule-figure"><div class="time-points"><span>100ms<br><b>switch out</b></span><span>105ms<br><b>wakeup</b></span><span>108ms<br><b>switch in</b></span></div><div class="schedule-bars"><div>잠든 구간 5ms</div><div>실행 대기 3ms</div></div><div class="timeline-label">CPU 밖에 있던 시간 8ms</div></div>
<div class="split"><div><h3>전환 기록만 있다면</h3><p>100 → 108ms 사이의<br>off-CPU 구간을 확인합니다.</p></div><div><h3>wakeup까지 있다면</h3><p>깨우기 이전과 이후를 나눠<br>다음 조사 범위를 좁힙니다.</p></div></div>
<div class="takeaway">빈 구간 전체를 I/O 대기라고 단정하지 않습니다.</div>''',
'''100ms에 잠든 스레드가 105ms에 깨워지고 108ms에 실행된다고 가정한 교육용 도해입니다. 앞 명령은 sched_switch와 sched_wakeup을 둘 다 수집하므로, 이 도해에 필요한 두 종류의 이벤트를 관측할 수 있습니다. 도해 수치 자체는 실제 수집 결과가 아닙니다.

계산과 읽는 순서
• 대상 TID가 prev_pid로 나타난 switch out이 100ms, next_pid로 나타난 switch in이 108ms라면 off-CPU 구간은 108−100=8ms입니다.
• 원시 trace의 이벤트 시각은 초 단위 표기일 수 있습니다. 여기서는 설명을 위해 ms로 환산했습니다. 함수 그래프의 duration 등 다른 출력과도 단위를 구분합니다.
• 대상이 잠든 상태로 전환됐고 105ms에 wakeup이 관측됐다면, 이 단순 사례의 수면 구간은 105−100=5ms, 실행 가능해진 뒤 CPU를 기다린 구간은 108−105=3ms입니다.
• switch out 때 이미 runnable(실행 가능한 상태)이었다면 5ms를 잠든 구간이라고 부르면 안 됩니다. sched_switch의 prev_state와 관련 이벤트를 확인합니다.
• I/O는 입출력, 락은 공유 자원 사용을 조절하는 동기화 수단입니다. 잠든 원인이 I/O·락·타이머 중 무엇인지는 이 데이터만으로 특정하지 못합니다.
실제 분석은 동일 TID·시계 기준·CPU 이동·유실·수집 구간 경계를 확인합니다. function_graph의 진입-복귀 시간도 스케줄링 시간 포함 옵션 등에 영향을 받으므로 CPU 시간과 바로 동일시하지 않습니다.''', 'tool-slide ft-slide', f'<a href="{FT}">스케줄링·시간 해석</a> · <a href="{EV}">이벤트 필드</a>')

add('bpftrace: 질문을 짧은 관측 프로그램으로', 'bpftrace', 780, 840, '''
<p class="lead">관측 지점 · 조건 · 액션을 조합합니다.</p>
<div class="probe-grammar"><div><b>관측 지점</b><code>tracepoint:…</code><span>언제 실행할까?</span></div><div><b>조건</b><code>/pid == 1234/</code><span>누구를 볼까?</span></div><div><b>액션</b><code>{ @n = count(); }</code><span>무엇을 남길까?</span></div></div>
<div class="split"><div><h3>준비된 이벤트</h3><p><code>tracepoint</code><br>커널에 정의된 관측 지점</p></div><div><h3>함수 진입·복귀</h3><p><code>kprobe / kretprobe</code> · 커널<br><code>uprobe / uretprobe</code> · 사용자 코드</p></div></div>
<div class="takeaway">처음에는 사용 가능한 tracepoint 하나와 집계 하나로 시작합니다.</div>''',
'''bpftrace는 관측 로직을 고수준 언어로 작성하고 eBPF 프로그램으로 실행하는 도구입니다. eBPF는 커널이 검증한 프로그램을 특정 지점에서 실행하는 기반 기술이며, 내부 컴파일 과정은 오늘 범위에서 제외합니다.

프로브 이름 읽기
• tracepoint: 커널에 미리 정의된 이벤트 지점입니다. 뒤에 범주와 이벤트 이름을 붙입니다.
• kprobe / kretprobe: 커널 함수의 진입 / 복귀를 관측합니다.
• uprobe / uretprobe: 사용자 공간 프로그램이나 라이브러리 함수의 진입 / 복귀를 관측합니다.
• ret는 return, 즉 함수에서 돌아오는 시점을 뜻합니다.

문법 읽기
/pid == 1234/의 슬래시는 선택 조건을 감싸고 ==는 같은 값인지 비교합니다. 중괄호는 수행할 액션을 감쌉니다. @n은 이름 붙인 맵이고 count()로 조건을 통과한 이벤트 횟수를 집계합니다.
tracepoint 이름과 필드의 실제 지원 여부를 확인해야 하며, 함수 프로브의 이름과 인자는 커널·바이너리에 따라 달라집니다.''', 'tool-slide bt-slide', f'<a href="{BT}">언어와 프로브</a>')

add('bpftrace: 특정 프로세스의 read 진입 세기', 'bpftrace', 840, 930, '''
<div class="split code-split"><div><h3>지원부터 확인</h3>'''+code('''sudo bpftrace --info
sudo bpftrace -l \\
  'tracepoint:syscalls:sys_enter_read' ''')+'''<p class="support">Linux 예시 · bpftrace 0.24 문서 기준<br>PID 1234는 실제 대상의 PID로 변경</p></div><div><h3>파일로 저장: read-count.bt</h3>'''+code('''tracepoint:syscalls:sys_enter_read
/pid == 1234/
{
  @reads[tid] = count();
}''')+'''</div></div>
'''+code('''sudo bpftrace read-count.bt
# 다른 터미널에서 문제를 재현하고 Ctrl+C로 종료''')+'''
<div class="takeaway">프로세스로 범위를 좁히고, 스레드별 read 호출 진입 횟수를 집계합니다.</div>''',
'''발표 핵심 · 1분 30초
“먼저 관측 지점이 지원되는지 확인합니다. 오른쪽 코드를 read-count.bt 파일로 저장하고 PID를 바꾼 뒤, 파일이 있는 디렉터리에서 실행합니다. 프로세스로 범위를 좁히고 스레드별 read 진입 횟수를 집계합니다. 다른 터미널에서 재현한 뒤 Ctrl+C를 누르면 다음 장처럼 맵이 출력됩니다.”
아래는 문법과 옵션을 물을 때 참고합니다.

명령어와 옵션
• sudo: 이어지는 명령을 관리자 권한으로 실행하는 셸 도구입니다. 권한과 커널 정책을 확인한 실습 환경을 전제로 합니다.
• --info: 현재 커널과 bpftrace 빌드가 지원하는 기능 정보를 출력합니다.
• -l 'tracepoint:syscalls:sys_enter_read': 지정한 이름·패턴에 맞는 사용 가능한 프로브를 나열합니다. 이 명령 자체가 read 호출을 수집하는 것은 아닙니다. 작은따옴표는 프로브 문자열을 그대로 전달하며, 줄 끝 역슬래시는 다음 줄로 명령을 이어 씁니다.
• bpftrace read-count.bt: read-count.bt에 저장한 관측 프로그램을 읽어 실행합니다. 파일명은 옵션이 아니라 실행할 스크립트의 경로입니다.

코드 읽기
• tracepoint:syscalls:sys_enter_read는 tracepoint 종류, syscalls 범주, read 진입 이벤트의 조합입니다. 목록에 실제로 있는지 확인합니다.
• read는 파일이나 소켓 등의 데이터를 읽는 시스템 호출입니다. 시스템 호출은 사용자 프로그램이 커널에 작업을 요청하는 경계이며, sys_enter_read는 그 요청에 들어가는 시점입니다.
• /pid == 1234/는 해당 프로세스의 이벤트만 통과시키는 조건입니다. pid는 프로세스 ID, tid는 스레드 ID입니다.
• 중괄호 안은 조건이 맞는 이벤트마다 수행할 액션입니다. @reads는 이름 붙인 맵, [tid]는 스레드별 키, count()는 이벤트 횟수 집계입니다. 세미콜론은 문장을 끝냅니다.
• PID 1234의 모든 스레드를 대상으로 하고 tid별로 나눠 셉니다. 종료는 Ctrl+C이며 기본 동작으로 채워진 맵이 출력됩니다.
프로세스 이름은 중복되거나 길이 제한이 있어 이 예시는 PID를 사용합니다. 예제 파일은 부록에서 내려받을 수 있습니다. 실제 Linux 실행 검증 결과는 아닙니다.''', 'tool-slide bt-slide', f'<a href="{BC}">--info / -l / 종료</a> · <a href="{BS}">pid / tid / count</a>')

add('bpftrace: 집계가 답하는 질문을 확인하기', 'bpftrace', 930, 1020, '''
<div class="split"><div><p class="example-tag">교육용 출력 예시</p>'''+code('''@reads[1234]: 90
@reads[1240]: 10''')+'''<p>“어느 스레드에서 read 진입을 많이 봤나?”<br>이 관측 구간에서는 TID 1234입니다.</p></div><div><h3>이 결과로 알 수 없는 것</h3><ul><li>read가 성공했는지</li><li>실제로 읽은 바이트 수</li><li>한 호출에 걸린 시간</li></ul></div></div>
<div class="measure-menu"><span><code>count()</code> 횟수</span><span><code>sum(값)</code> 합계</span><span><code>hist(값)</code> 분포</span></div>
<div class="takeaway">성공 여부·바이트는 반환값을, 지연은 진입과 복귀의 연결을 추가합니다.</div>''',
'''이 출력은 스크립트의 실제 실행 결과가 아니라 교육용 가정입니다. @reads[1234]: 90은 키 TID 1234에 90회가 집계됐다는 뜻이며, 1240도 같은 PID에 속한 다른 스레드라고 가정합니다.

집계 함수
• count(): 조건을 통과한 이벤트의 발생 횟수입니다.
• sum(값): 이벤트마다 전달한 값을 더합니다. 반환 바이트를 더하려면 음수 오류와 0바이트 반환을 구분해야 합니다.
• hist(값): 값을 구간별로 묶어 빈도를 표시하는 로그 스케일 히스토그램입니다. 지연처럼 대부분 짧지만 일부 긴 값이 있는 분포를 보기 좋습니다. 값의 단위가 자동으로 시간이 되는 것은 아니므로, 입력을 ns에서 μs로 바꿨다면 그 단위를 명시합니다.

질문에 맞는 이벤트
호출 진입은 요청을 관측한 것이므로 성공이나 처리량을 알려주지 않습니다. 90회가 10회보다 많다는 사실만으로 해당 스레드가 더 느리거나 병목이라고 결론내릴 수는 없습니다. 반환 바이트는 sys_exit_read의 반환값을 봐야 합니다. 지연은 진입 시각을 저장하고 복귀 때 차이를 계산합니다. 스레드 식별·누락 이벤트·맵 정리도 필요합니다. 진입-복귀의 경과 시간은 그 사이 대기가 포함될 수 있으므로 CPU 실행 시간과 구분합니다.''', 'tool-slide bt-slide', f'<a href="{BS}">집계 함수</a> · <a href="{BT}">tracepoint</a>')

add('웹페이지 소개: 어떤 작업이 쉬워지나요?', '웹 시연 · 작성 예정', 1020, 1080, '''
<div class="author-guide"><b>작성 가이드</b><span>실제 웹페이지 이름·접속 주소와 대표 화면을 넣고, 줄어드는 작업을 한 문장으로 설명하세요.</span></div>
<div class="placeholder-grid">'''+blank('wrapper-intro-screen','대표 화면','웹페이지 화면을 넣으세요',True)+blank('wrapper-intro-text','소개 문장 · 주소','실제 내용 작성')+'''</div>''',
'''이 슬라이드는 의도적으로 비워 두었습니다. 웹페이지의 실제 첫 화면과 주소를 넣습니다. 기존 작업과 웹페이지 작업을 비교할 때는 확인된 기능만 설명합니다. E를 눌러 빈 영역에 텍스트를 적거나 이미지를 넣을 수 있습니다. 이 파트는 1분이며 기능을 전부 열거하지 말고 오늘 시연할 흐름으로 연결합니다.''', 'placeholder')

add('시연 준비: 대상과 수집 조건', '웹 시연 · 작성 예정', 1080, 1200, '''
<div class="author-guide"><b>작성 가이드</b><span>대표 문제 하나를 정하고 실제 도구 선택·대상·수집 시간 입력 화면과 선택 이유를 넣으세요.</span></div>
<div class="placeholder-grid">'''+blank('wrapper-setup-screen','설정 화면','실제 화면 캡처',True)+blank('wrapper-setup-text','대상 · 재현 동작 · 수집 조건','실제 내용 작성')+'''</div>''',
'''이 슬라이드는 사용법을 추측해서 채우지 않았습니다. 실제 UI의 명칭과 순서를 사용합니다. 준비할 내용: 재현할 증상, 사용할 도구와 이유, 대상 프로세스 또는 스레드, 수집 시간, 필요한 권한. 화면 입력과 앞서 설명한 원시 도구 옵션이 어떻게 대응되는지 하나만 짚습니다. 예상 2분.''', 'placeholder')

add('시연 실행: 수집하고 재현하기', '웹 시연 · 작성 예정', 1200, 1320, '''
<div class="author-guide"><b>작성 가이드</b><span>실제 시작·종료 절차와 수집 중 재현할 동작을 넣으세요. 현장 시연이 막힐 때 쓸 캡처도 준비하세요.</span></div>
<div class="placeholder-grid">'''+blank('wrapper-run-screen','수집 화면','실제 화면 캡처',True)+blank('wrapper-run-text','실행 순서 · 완료 확인','실제 내용 작성')+'''</div>''',
'''실제 래핑툴의 수집 시작 버튼이나 명령, 재현 동작, 종료와 저장 확인을 채웁니다. 아직 알려지지 않은 버튼명이나 자동화 기능은 적지 않았습니다. 현장에서는 짧은 수집 한 번만 하고, 지연 또는 연결 문제가 있으면 준비된 캡처로 전환합니다. 예상 2분.''', 'placeholder')

add('시연 해석: 결과에서 다음 행동까지', '웹 시연 · 작성 예정', 1320, 1500, '''
<div class="author-guide"><b>작성 가이드</b><span>실제 결과 화면에서 볼 지점 하나를 표시하고, 확인한 사실·아직 모르는 점·다음 측정을 구분하세요.</span></div>
<div class="placeholder-grid">'''+blank('wrapper-result-screen','결과 화면','실제 결과 캡처',True)+blank('wrapper-result-text','관측 사실 · 해석 · 다음 행동','실제 내용 작성')+'''</div>''',
'''실제 결과가 들어갈 빈 슬라이드입니다. 원인이라고 단정하기 전에 관측 사실을 먼저 말합니다. 예를 들어 높은 비중의 경로, 특정 off-CPU 구간, 특정 조건의 집계 같은 증거 하나에 집중합니다. 샘플·이벤트 유실이나 심볼 누락이 있으면 해석 범위를 함께 말합니다. 세 도구를 모두 반복 실행하기보다는 대표 문제 하나를 마무리합니다. 예상 3분.''', 'placeholder')

add('첫 사용: 여기서 시작하세요', '첫 사용 · 작성 예정', 1500, 1560, '''
<div class="author-guide"><b>작성 가이드</b><span>실제 접속 주소, 지원 환경·권한, 따라 할 예제 하나, 실패 시 확인할 곳을 넣으세요.</span></div>
<div class="onboarding-slots">'''+blank('wrapper-first-url','접속 주소','실제 주소 작성')+blank('wrapper-first-env','지원 환경 · 필요한 권한','실제 내용 작성')+blank('wrapper-first-example','첫 예제 · 문제 확인 경로','실제 내용 작성')+'''</div>''',
'''실제 접속 주소와 지원 환경을 확인한 후 작성합니다. 청중이 바로 따라 할 예제 하나와 오류·지원 안내의 위치를 넣습니다. 연락처나 접근 권한을 공개해도 되는지 확인하고 공개 가능한 정보만 사용합니다. 래핑툴의 실제 기능과 사용법은 비워 둔 상태입니다. 예상 1분.''', 'placeholder')

add('첫 측정은 작게, 해석은 질문에 맞게', '정리', 1560, 1620, '''
<div class="closing-lines"><p><span class="sp">simpleperf</span><strong>CPU 사용이 집중된 경로</strong></p><p><span class="ft">ftrace</span><strong>이벤트의 순서와 시간 구간</strong></p><p><span class="bt">bpftrace</span><strong>내 조건에 맞춘 관측과 집계</strong></p></div>
<div class="takeaway">질문 하나 → 짧은 수집 → 결과 확인 → 다음 질문</div>
<p class="support">비교할 때는 같은 대상·부하·구간을 사용하고, 수집 설정과 유실 여부를 남깁니다.</p>''',
'''청중에게 기억해 달라는 것은 도구별 옵션이 아니라 질문과 증거의 연결입니다. 처음에는 짧게 측정하고 범위를 좁힙니다. 결과에 따라 다음 질문이 생기면 필요한 도구나 이벤트를 추가합니다. 웹페이지 사용법은 직전 시연과 첫 사용 안내에 연결합니다. 27분에 이 슬라이드를 마치면 질의응답 3분이 남습니다.''')

add('어떤 문제에 써보고 싶으신가요?', '질의응답', 1620, 1800, '''
<div class="qa"><p class="qa-mark">?</p><div><p class="lead">지금 겪는 증상에서 시작해봅시다.</p><h2>무엇이 느린가요?<br>어떤 증거가 필요할까요?</h2><p>도구 선택 · 적용 환경 · 결과 해석</p></div></div>
<p class="support">환경과 출처는 뒤의 부록에 정리했습니다.</p>''',
'''질문이 없으면 어떤 증상에 먼저 써보고 싶은지 물어봅니다. CPU가 높지 않은데 느리면 무엇을 볼지, 높은 샘플 비중만으로 원인을 확정할 수 있는지처럼 본문과 연결된 질문을 받아도 좋습니다. 실제 환경의 지원 여부는 부록 체크리스트로 확인합니다. 30분이 되면 마무리하고 부록은 필요할 때만 엽니다.''', 'qa-slide')

add('부록: 실행 전에 확인할 것', '부록 · 시간 외', None, None, '''
<table class="env-table"><thead><tr><th>도구</th><th>먼저 확인</th><th>결과가 안 보일 때</th></tr></thead><tbody>
<tr><td class="sp">simpleperf</td><td>Android 대상 · 앱 권한<br>이벤트 · 호출 스택 지원</td><td>대상·재현 구간 · 심볼 누락<br>스택 복원 실패 · 샘플 유실</td></tr>
<tr><td class="ft">ftrace</td><td>커널 설정 · tracefs · 권한<br>이벤트와 필드 · TID 필터</td><td>이벤트 enable · 시계 설정<br>잘못된 필터 · 버퍼 유실</td></tr>
<tr><td class="bt">bpftrace</td><td><code>--info</code> · <code>-l</code> · <code>-lv</code><br>권한 · 프로브와 타입</td><td>대상 PID · 조건 · 이벤트 발생<br>지원 기능 · 맵·출력 유실</td></tr></tbody></table>
<div class="callout"><b>예제 명령은 환경에 맞춰 확인해야 합니다.</b><p>이 자료는 macOS에서 제작했습니다. Linux/Android 실제 수집 결과로 표시한 예시는 없습니다.</p></div>''',
'''이 표는 실행 전 확인이나 질문 대응용입니다. simpleperf는 앱과 기기 정책, ftrace와 bpftrace는 커널 설정과 권한에 영향을 받습니다.

bpftrace 확인 옵션
• --info: 커널과 bpftrace 빌드의 기능 지원 정보를 표시합니다.
• -l '프로브 패턴': 사용 가능한 프로브 이름을 찾습니다.
• -lv '프로브 패턴': -l(목록)과 -v(상세 출력)를 함께 써 프로브의 인자와 타입 등 추가 정보를 확인합니다. 예: sudo bpftrace -lv 'tracepoint:syscalls:sys_enter_read'.

심볼은 함수 이름 같은 식별 정보이며, 누락되면 주소만 보일 수 있습니다. 스택 복원은 샘플 시점의 호출 경로를 재구성하는 작업입니다. 유실은 수집·출력 과정에서 기록을 놓친 것으로, 이벤트가 없었다는 뜻과 구분합니다. 공식 문서와 실제 지원 출력이 우선하며 본문 수치와 도해는 모두 교육용입니다.''', source=f'<a href="{SP}">simpleperf</a> · <a href="{FT}">ftrace</a> · <a href="{BC}">bpftrace</a>')

add('부록: 더 읽기와 예제', '부록 · 시간 외', None, None, f'''
<div class="source-list"><div><h3>simpleperf</h3><a href="{SP}" target="_blank" rel="noreferrer">AOSP 명령어와 결과 해석</a><a href="https://android.googlesource.com/platform/system/extras/+/refs/heads/main/simpleperf/doc/android_application_profiling.md" target="_blank" rel="noreferrer">Android 앱 프로파일링</a></div>
<div><h3>ftrace</h3><a href="{FT}" target="_blank" rel="noreferrer">Linux ftrace 문서</a><a href="{EV}" target="_blank" rel="noreferrer">이벤트 설정·필드·필터</a></div>
<div><h3>bpftrace</h3><a href="{BT}" target="_blank" rel="noreferrer">0.24 언어</a><a href="{BC}" target="_blank" rel="noreferrer">0.24 명령행</a><a href="{BS}" target="_blank" rel="noreferrer">0.24 표준 라이브러리</a></div></div>
<div class="resource-links"><a href="read-count.bt" download>read-count.bt 내려받기</a><a href="https://kz-webhost.github.io/bpftrace-study/" target="_blank" rel="noreferrer">bpftrace 한국어 학습 노트</a><a href="https://kz-webhost.github.io/simpleperf-study/" target="_blank" rel="noreferrer">simpleperf 한국어 학습 노트</a></div>
<p class="support">문서 확인: 2026-12-15 · bpftrace 예제는 0.24 문서 기준 · 최신 버전이라는 뜻은 아닙니다.</p>''',
'''슬라이드 하단의 출처 링크와 이 부록에서 상세 문서로 이동할 수 있습니다. bpftrace 버전은 최신이라는 주장이 아니라 예제의 문서 기준입니다. simpleperf와 Linux 문서는 현재 공식 문서를 참고했으며 실제 대상 버전과 기능은 별도로 확인합니다. 링크가 외부 사이트로 열리므로 질의응답에서 필요할 때만 이동합니다.''')

def clock(sec):
    return f'{sec//60:02d}:{sec%60:02d}'

parts=[]
for i,s in enumerate(slides):
    time = '부록' if s['start'] is None else f'{clock(s["start"])}–{clock(s["end"])}'
    title = '' if s['kind']=='cover' else f'<h2 class="slide-title">{escape(s["title"])}</h2>'
    source = f'<div class="slide-source">출처: {s["source"]}</div>' if s['source'] else ''
    parts.append(f'''<section class="slide {s['kind']}" id="slide-{i+1}" aria-label="{i+1}. {escape(s['title'])}" data-title="{escape(s['title'],quote=True)}" data-section="{escape(s['section'],quote=True)}" data-start="{s['start'] if s['start'] is not None else ''}" data-end="{s['end'] if s['end'] is not None else ''}">
      <header class="slide-header"><span>{escape(s['section'])}</span><span>{time}</span></header>{title}
      <div class="slide-body">{s['body']}</div>{source}
      <footer class="slide-footer"><span>성능 관측 도구와 웹페이지 활용</span><span>{i+1:02d} / {len(slides):02d}</span></footer>
      <aside class="speaker-notes">{escape(s['notes'])}</aside></section>''')

css=(ROOT/'assets/style.css').read_text()
js=(ROOT/'assets/app.js').read_text()
html='''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noimageindex"><meta name="color-scheme" content="light">
<title>느린 이유를 찾는 세 가지 시선 | 30분 발표</title>
<style>'''+css+'''</style></head><body>
<a class="skip-link" href="#deck">슬라이드로 이동</a>
<main id="workspace"><div id="deck" tabindex="-1">'''+''.join(parts)+'''</div>
<aside id="notes-panel" hidden aria-label="발표자 노트"><div class="panel-heading"><h2>발표자 노트</h2><button id="close-notes" aria-label="노트 닫기">×</button></div><p id="notes-time"></p><h3 id="notes-title"></h3><div id="notes-copy"></div><h3>다음 슬라이드</h3><p id="next-title"></p><p class="panel-help">N으로 노트 닫기 · 화면 공유 전에는 노트를 숨기세요.</p></aside></main>
<nav class="toolbar" aria-label="발표 조작"><div class="nav-controls"><button id="prev" aria-label="이전 슬라이드">←</button><span id="counter" aria-live="polite"></span><button id="next" aria-label="다음 슬라이드">→</button><button id="overview-button" aria-label="목차 열기" title="목차 (O)">목차</button></div><div class="timer-controls"><button id="timer" title="타이머 시작 / 일시 정지">▶ 00:00</button><button id="timer-reset" aria-label="타이머 초기화" title="타이머 초기화">↺</button><span id="schedule"></span></div><div class="view-controls"><button id="notes-button" aria-pressed="false" title="발표자 노트 (N)">노트</button><button id="edit-button" aria-pressed="false" title="빈 영역 편집 (E)">편집</button><button id="export-button" title="작성한 내용이 포함된 단일 HTML 저장">HTML 저장</button><button id="print-button" title="인쇄 / PDF로 저장 (P)">인쇄</button><button id="fullscreen-button" title="전체 화면 (F)">전체 화면</button><button id="help-button" aria-label="단축키 도움말">?</button></div></nav>
<div id="progress" role="progressbar" aria-label="발표 진행" aria-valuemin="1" aria-valuemax="23"><div></div></div>
<dialog id="overview"><div class="dialog-head"><h2>발표 목차</h2><button data-close="overview" aria-label="목차 닫기">×</button></div><p>본 발표 21장 / 부록 2장 · 30분</p><div id="overview-list"></div></dialog>
<dialog id="help"><div class="dialog-head"><h2>발표 조작</h2><button data-close="help" aria-label="도움말 닫기">×</button></div><dl><dt>→ / Space / Page Down</dt><dd>다음 슬라이드</dd><dt>← / Page Up</dt><dd>이전 슬라이드</dd><dt>Home / End</dt><dd>처음 / 마지막</dd><dt>F / N / O</dt><dd>전체 화면 / 발표자 노트 / 목차</dd><dt>E / P</dt><dd>빈 영역 편집 / 인쇄</dd></dl><p>편집을 켜면 래핑툴의 빈 영역에 글이나 이미지를 넣을 수 있습니다. 이 브라우저에 자동 저장되며, HTML 저장으로 작성 내용을 포함한 파일을 받을 수 있습니다.</p><p>타이머는 눌러서 시작·일시 정지합니다. 자동으로 슬라이드를 넘기지 않습니다.</p></dialog>
<input id="image-file" type="file" accept="image/png,image/jpeg,image/webp,image/gif" hidden>
<p id="status" role="status" hidden></p><script id="saved-draft" type="application/json">{}</script>
<script>'''+js+'''</script></body></html>'''
(ROOT/'index.html').write_text(html)
(ROOT/'404.html').write_text('''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noimageindex"><title>페이지를 찾을 수 없습니다</title></head><body><h1>페이지를 찾을 수 없습니다</h1><p><a href="./">발표로 돌아가기</a></p></body></html>''')
(ROOT/'read-count.bt').write_text('''// bpftrace 0.24 문서 기준. 1234는 실제 대상 프로세스의 PID로 변경하세요.
// 실제 환경에서 --info와 -l로 지원을 확인한 후 실행합니다.
// 실행: sudo bpftrace read-count.bt / 종료: Ctrl+C
tracepoint:syscalls:sys_enter_read
/pid == 1234/
{
  @reads[tid] = count();
}
''')
(ROOT/'slides.json').write_text(json.dumps([{k:v for k,v in s.items() if k not in ('body','source')} for s in slides],ensure_ascii=False,indent=2)+'\n')
print(f'Built {len(slides)} slides; main talk ends at 30:00; wrapper slides are blank.')
