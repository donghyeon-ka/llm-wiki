---
description: 오늘 날짜의 일일 노트 파일을 raw/daily-notes/에 스캐폴딩
argument-hint: <선택: 날짜 YYYY-MM-DD, 비우면 오늘>
---

오늘(또는 지정 날짜)의 일일 노트를 생성합니다.

**대상 날짜:** $ARGUMENTS (비어 있으면 오늘 날짜)

## 작업 절차

1. **날짜 결정**
   - 인자가 있으면 `YYYY-MM-DD` 포맷 검증 후 사용
   - 비어 있으면 시스템 오늘 날짜 사용

2. **파일 존재 확인**
   - `raw/daily-notes/YYYY-MM-DD.md`가 이미 있으면 **덮어쓰지 말 것**. 기존 파일 경로만 안내하고 종료.

3. **스캐폴딩**
   - `templates/daily-note-template.md`를 복사해 `raw/daily-notes/YYYY-MM-DD.md` 생성
   - frontmatter의 `title`, `date`를 실제 날짜로 치환
   - 본문의 `# YYYY-MM-DD` 헤더도 실제 날짜로 치환

4. **사용자 안내**
   - 파일 경로 출력
   - "오늘 작업 시작/종료 시 채워주세요" 한 줄

## 규칙

- 이 명령은 **스캐폴딩만** 합니다. 내용을 추측해서 채우지 마세요.
- 일일 노트의 **promotable 추출**은 별도 작업 (`/ingest raw/daily-notes/YYYY-MM-DD.md`)으로 진행.
- 로그(`wiki/log.md`)는 기록하지 않습니다 (매일 생성되므로 로그가 노이즈가 됨). `/ingest`가 실행될 때만 로그.
