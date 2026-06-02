---
title: job-posting / {{company}}-{{role-slug}}
source_type: job-posting
status: raw
related_branches: []
related_projects: []
tags: [job-posting]
created: YYYY-MM-DD
posting_url:
archive_url:
status_label: collected
---

# job-posting: {{company}} — {{role}}

> Layer: `raw/job-postings/` — 채용공고 **원본 수집·블로그 글감 추출**. 다듬어진 블로그 초안은 `/blogify` 후 `wiki/blog/`에 별도 작성. 원본은 raw에 영구 보관.
> `status_label`: `collected` | `analyzed` | `topics-extracted` | `derived-to-blog` | `passed-on`

## Parent / 부모

> 이 채용공고가 어느 작업·프로젝트와 연결되는지. **최소 1개 필수.** 특정 작업과 무관한 일반 시장 조사면 `[[raw/project-notes/<project>]]` (커리어 메인 프로젝트) 로 연결.

- `[[raw/branch-notes/{{branch-name}}]]` — <어떤 작업과 연관된 채용 요건인지>
- (또는) `[[raw/project-notes/{{project-name}}]]`

## 채용공고 출처 / Posting source

- 회사: {{company}}
- 역할: {{role}}
- 공고 URL: <원본 URL>
- 아카이브 URL:
- 수집 날짜: YYYY-MM-DD
- 마감 (있다면):

## 요구 사항 / Requirements (원문 핵심 발췌)

> 공고에서 직접 인용. 자기 해석 추가하지 말 것. 해석은 §분석에 별도.

- 필수 (Required):
  - <원문 인용 1>
  - <원문 인용 2>
- 우대 (Preferred):
  - <원문 인용 1>
  - <원문 인용 2>

## 분석 / Analysis

> 위 원문에 대한 내 해석. 사실과 분리.

### 내가 이미 갖춘 것

- <항목> — 근거: `[[raw/branch-notes/<...>]]` 또는 `[[wiki/projects/<...>]]`

### 부족한 것

- <항목> — 학습 계획: <어떻게 보강할지>

### 흥미로운 신호

- <기술 스택이나 키워드 중 처음 보는 것 / 트렌드 신호>

## 블로그 글감 / Blog topics

> 이 공고가 자극한 글감. wiki/blog/ 초안 후보가 됨.

- 글감 1: <한 문장 요지>
  - 타깃 독자:
  - 인용할 raw 자료: `[[raw/official-docs/<...>]]`, `[[raw/branch-notes/<...>]]`
  - 예상 derived 위치: `[[wiki/blog/<slug>]]`
- 글감 2: ...

## 면접 글감 / Interview prep candidates

> 이 공고가 자극한 면접 질문 후보. raw/interviews/로 분리해 별도 노트 만들지 결정.

- 예상 질문 1 — 후속 raw 노트: `[[raw/interviews/<...>]]` (생성 시)
- 예상 질문 2: ...

## Sources / 근거 자료

> 공고 평가 또는 글감 작성에 인용된 자료.

- `[[raw/official-docs/<...>]]`
- `[[raw/company-tech-blogs/<...>]]`

## 결정 / Decision

> 이 공고에 대한 액션. 면접 준비 / 블로그 초안 작성 / 패스 / 보관만.

- 액션: `apply` | `prep-only` | `blog-only` | `pass-but-archive`
- 이유 (1~2줄):

## Related / 관련

- 같은 회사 다른 공고: `[[raw/job-postings/<...>]]`
- 유사 역할 다른 공고: `[[raw/job-postings/<...>]]`
- 파생된 블로그: `[[wiki/blog/<...>]]`
- 파생된 면접 노트: `[[raw/interviews/<...>]]`
