---
description: 빈 브랜치 노트를 source claim 기반으로 채우고(필요시 자동조사) 끝에 /depth로 검증
argument-hint: <브랜치 이름> [추가 source URL ...]
---

`/branch` 로 만든 빈 브랜치 노트를 **되묻지 않을 수준으로 채우는** 오케스트레이터입니다.
source claim 에서 결정 후보·대안 비교를 도출하고, 근거 없는 결정은 **먼저 자동조사**한 뒤 그래도 없으면 `UNSUPPORTED_DECISION` 으로 라벨링하고, 끝에 `/depth` 로 깊이를 검증합니다.

**브랜치 이름:** $ARGUMENTS

## 참조 (작업 시 정독)

- `rules/subagent-input-contracts.md` — 본 명령 + dispatch 할 agent 들의 입력 계약
- `rules/branch-depth-gate.md` — 끝에 적용할 깊이 판정 4축(R1~R4)
- `templates/branch-note-template.md` — 채울 대상 구조(특히 `## Decision Evidence Map`, `## 구현 가이드`)
- `CLAUDE.md` §11, §15 — 근거 없는 결정 금지, 근거 기반 구현 명세

## 작업 절차

1. **전제 확인**
   - 인자 비면 브랜치 이름 요청(종료). `.md`·prefix 누락은 관대히 보정(`rules/naming-conventions.md` §2.1).
   - `raw/branch-notes/<slug>.md` 가 **없으면** 생성하지 말고 `/branch <slug>` 먼저 실행하도록 안내(종료). 채움은 본 명령, 생성은 `/branch`.
   - 노트의 `## Parent` 가 비어 있으면 `NEEDS_CONTEXT`.

2. **Sources 수집**
   - 노트의 `## Sources / 근거` 표 + 인자로 받은 추가 URL 을 합친다.
   - URL 이면 `wiki-source-summarizer` dispatch (source_type + parent + 정당화 결정 한 줄 전달 — 입력 계약 §wiki-source-summarizer). 결과 raw 의 Claim ID 를 수집.

3. **결정 후보 추출**
   - 수집한 source Claim 과 노트의 `## TODO`·`## 결정 사항` 에서 *내려야 할 결정*과 *각 결정의 대안*을 도출.
   - 각 후보를 `Decision ID`(D1, D2 …)로 부여.

4. **자동조사 (bounded — DD4)**
   - Supporting Claim 이 없는 결정마다 `wiki-decision-researcher` dispatch (decision_topic + parent_branch + constraints + N — 입력 계약 §wiki-decision-researcher). 공식문서 + 대기업 블로그를 webfetch 로 조사해 대안 비교 + Claim 생성.
   - **bound: 회당 최대 6개 결정.** 초과분은 채우지 말고 `deferred` 목록으로 보고(절대 silent 절단 금지). 사용자가 재실행하거나 수동 조사.
   - 조사는 **개수가 아니라 근거** — 회사 블로그 1개로 "공식" 승격 금지(`rules/branch-depth-gate.md` 출처 타입 적정성).

5. **라벨링**
   - 조사 후에도 근거가 없는 결정은 **추측 금지**. `Decision Evidence Map` 에 `UNSUPPORTED_DECISION` + trade-off 한 줄로 남긴다.
   - 구현 가이드의 근거 없는 detail 은 `UNSUPPORTED_IMPL_DECISION` 라벨(CLAUDE.md §15.5 R2).

6. **노트 채움 (기존 표 포맷 유지)**
   - `## Decision Evidence Map` 표를 채운다: Decision / 선택 조건(언제 이 결정/언제 대안) / Supporting Claims(`raw/<slug>.md#C1`) / Evidence Strength / Open Risk.
   - `## 구현 가이드` 는 in-scope 항목을 명명·경로·메커니즘으로 구체화하거나 `UNSUPPORTED_IMPL_DECISION` 라벨(CLAUDE.md §15.5 3-rule).
   - 파일 편집은 직접 Edit 하거나 대규모면 `wiki-doc-author`(mode=migrate)에 위임. **기존 사용자 작성 본문 보존.**

7. **자동 /depth (DD2)**
   - `python3 .claude/hooks/wiki_structure_lint.py --file raw/branch-notes/<slug>.md` (1차 구조).
   - 통과(또는 경미)하면 `branch-depth-auditor` dispatch (2차 의미 R1~R4).
   - 종합 판정 `Ready`(Blocking 0) / `Not ready` 를 그대로 보고.

8. **요약 보고 (DD5 — 짧게, 상세는 노트에)**
   - 사람이 5초에 읽을 요약만: `채운 결정 N / UNSUPPORTED K / 조사한 결정 M / deferred D / depth: Ready|Not ready`.
   - Not ready 면 *무엇을 더 채워야 하는지* 한 줄씩(auditor finding 인용). 상세는 노트 본문에.

## 규칙

- **추측해서 FACT 로 채우지 않는다.** 근거 없으면 자동조사 → 실패 시 `UNSUPPORTED_*` 라벨(CLAUDE.md §11).
- **기존 본문 보존** — 채움은 빈 셀/skeleton 에만. 사용자가 쓴 결정·메모를 덮어쓰지 않는다.
- **자동조사는 bounded** — §4 의 6개 한도. 초과는 `deferred` 명시(`UNBOUNDED_RESEARCH` 실패 모드 방지).
- **새 agent 를 만들지 않는다** — 기존 서브에이전트(`wiki-source-summarizer` / `wiki-decision-researcher` / `wiki-doc-author`)만 dispatch.
- **검증은 /depth 에 위임** — 본 명령은 *채움*에 집중. 깊이 판정 로직을 중복 구현하지 않는다.
- `wiki/log.md` 기록 안 함(브랜치 작업은 빈번, 로그 노이즈) — `/branch`·`/depth` 와 동일 정책.
</content>
