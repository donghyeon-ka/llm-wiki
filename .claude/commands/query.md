---
description: wiki 기반 질의응답
argument-hint: <질문>
---

wiki를 기반으로 질문에 답합니다.

**질문:** $ARGUMENTS

## 작업 절차

1. **wiki/ 우선 검색**
   - 관련 키워드로 `wiki/` 전체 grep
   - frontmatter `tags`, `related_projects` 매칭
   - 관련 문서 2–5개 식별

2. **필요 시 raw 확인**
   - wiki에 정리된 내용이 부족하거나 출처 검증이 필요하면 `raw/` 추가 확인

3. **답변 구성**
   - 항상 **canonical(`wiki/concepts/`, `wiki/projects/`)을 우선** 검색. raw는 검증 보조로만 사용.
   - 다음 3구분을 **명확히 분리**:
     - **사실 (verified)**: canonical 문서에 `status: reviewed | verified | published-ready`이고 Sources가 있는 내용
     - **추론 (inferred)**: canonical 내용을 조합한 결론
     - **확인 필요 (needs-confirmation)**: wiki에 없거나 stale, 또는 원천 status가 `draft` 이하인 부분

4. **출처 명시**
   - 답변 끝에 참고한 wiki 문서를 `[[wikilink]]`로 나열

5. **문서화 제안**
   - 답변 과정에서 wiki에 없거나 stale한 내용이 있었다면
   - "다음 자료를 raw로 추가하고 `/ingest`하시는 것을 추천합니다" 형태로 제안

## 규칙

- **wiki에 없는 내용을 wiki 출처처럼 답하지 말 것.** 모르면 모른다고.
- 프로젝트 관련 답변은 반드시 증거 등급을 함께 표시.
- 면접/이력서 직결 답변은 `/lint` 통과한 문서만 사실로 인용.
- 답변 길이는 질문 규모에 비례. 짧은 질문에 긴 답 X.
