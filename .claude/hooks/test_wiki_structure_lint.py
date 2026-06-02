#!/usr/bin/env python3
"""wiki_structure_lint.py 단위 테스트 (stdlib unittest)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

# 하이픈 모듈명이 아니라 언더스코어 — 직접 spec 로드
_SPEC = importlib.util.spec_from_file_location(
    "wsl", str(Path(__file__).with_name("wiki_structure_lint.py")))
wsl = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(wsl)


def _doc(*lines):
    """check_c2 입력용 최소 doc dict."""
    return {"lines": list(lines)}


def _codes(findings):
    return [c for (c, _ln, _msg) in findings]


class TestBacktickPairing(unittest.TestCase):
    def setUp(self):
        # 타깃 존재로 BROKEN_LINK 격리 — 'foo'는 vault에 있다고 가정
        self.vp = {"raw/x/foo"}
        self.vb = {"foo": ["raw/x/foo"]}
        self.root = Path("/nonexistent")

    def test_cross_cell_codespans_not_flagged(self):
        # 서로 다른 칸의 인라인코드 사이 정상 위키링크 (짝수 backtick) → 오탐 아님
        line = "| D1 | `AUTH` 응답 | [[foo]] (`note` 보강) | `strength` |"
        f = wsl.check_c2(_doc(line), self.vp, self.vb, self.root, {})
        self.assertNotIn("BACKTICK_WRAPPED_LINK", _codes(f))

    def test_codespan_link_ignored(self):
        # 인라인 code span 내부 링크 → 의도적 비활성 표기(템플릿/rules 예시/로그), 위반 아님 → 무시
        line = "예시 문법: `[[foo]]` 처럼 씁니다"
        f = wsl.check_c2(_doc(line), self.vp, self.vb, self.root, {})
        self.assertEqual(f, [])

    def test_codespan_broken_target_also_ignored(self):
        # code span 내부면 타깃이 없어도 무시(그래프 ghost 안 생김)
        line = "rules 예시: `[[raw/nonexistent/foo]]`"
        f = wsl.check_c2(_doc(line), self.vp, self.vb, self.root, {})
        self.assertEqual(f, [])

    def test_double_backtick_codespan_ignored(self):
        # 이중 백틱 code span(로그에서 `[[X]]` 리터럴 표기) → 무시(오탐 아님)
        line = "이전엔 `` [[X]] `` 였다가 unwrap"
        f = wsl.check_c2(_doc(line), self.vp, self.vb, self.root, {})
        self.assertEqual(f, [])

    def test_bare_link_after_codespan_still_flagged(self):
        # 같은 줄에 code span 뒤 *맨* 위키링크는 여전히 검출
        line = "`` [[X]] `` → [[raw/nonexistent/y]] 적용"
        f = wsl.check_c2(_doc(line), self.vp, self.vb, self.root, {})
        self.assertIn("BROKEN_LINK", _codes(f))


class TestHeadingAnchor(unittest.TestCase):
    def _vault(self, d):
        root = Path(d)
        (root / "wiki").mkdir()
        tgt = root / "wiki" / "t.md"
        tgt.write_text("# Title\n\n## Real Heading\n\nbody real heading mention\n")
        return root

    def test_existing_heading_passes(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._vault(d)
            vp, vb = wsl.build_vault_index(root)
            f = wsl.check_c2(_doc("[[wiki/t#Real Heading]]"), vp, vb, root, {})
            self.assertNotIn("DANGLING_ANCHOR", _codes(f))

    def test_substring_only_match_now_dangling(self):
        # 'body'는 본문에만 있고 heading 아님 → 강화 후 DANGLING
        with tempfile.TemporaryDirectory() as d:
            root = self._vault(d)
            vp, vb = wsl.build_vault_index(root)
            f = wsl.check_c2(_doc("[[wiki/t#body]]"), vp, vb, root, {})
            self.assertIn("DANGLING_ANCHOR", _codes(f))

    def test_nonmd_anchor_skipped(self):
        # 비-md 타깃 + anchor → anchor 검사 skip (DANGLING 아님)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "raw").mkdir()
            (root / "raw" / "a.drawio").write_text("<xml/>")
            vp, vb = wsl.build_vault_index(root)
            f = wsl.check_c2(_doc("[[raw/a.drawio#x]]"), vp, vb, root, {})
            self.assertNotIn("DANGLING_ANCHOR", _codes(f))


class TestNonMdAttachment(unittest.TestCase):
    def test_drawio_target_resolves(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "raw" / "diagrams").mkdir(parents=True)
            (root / "raw" / "diagrams" / "arch.drawio").write_text("<xml/>")
            (root / "raw" / "notes").mkdir(parents=True)
            note = root / "raw" / "notes" / "n.md"
            note.write_text("see [[raw/diagrams/arch.drawio]]\n")
            vp, vb = wsl.build_vault_index(root)
            f = wsl.check_c2(_doc("see [[raw/diagrams/arch.drawio]]"),
                             vp, vb, root, {})
            self.assertNotIn("BROKEN_LINK", _codes(f))

    def test_missing_drawio_still_broken(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "raw").mkdir()
            vp, vb = wsl.build_vault_index(root)
            f = wsl.check_c2(_doc("see [[raw/diagrams/ghost.drawio]]"),
                             vp, vb, root, {})
            self.assertIn("BROKEN_LINK", _codes(f))

    def test_git_dir_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".git").mkdir()
            (root / ".git" / "obj.drawio").write_text("x")
            vp, vb = wsl.build_vault_index(root)
            self.assertNotIn(".git/obj.drawio", vp)


class TestClassify(unittest.TestCase):
    def test_rules_is_links_only(self):
        self.assertEqual(wsl.classify("rules/branch-depth-gate.md"), "links")

    def test_log_and_moc_links_only(self):
        self.assertEqual(wsl.classify("wiki/log.md"), "links")
        self.assertEqual(wsl.classify("wiki/llm-wiki.md"), "links")  # layer 최상위 직속

    def test_normal_doc_full(self):
        self.assertEqual(wsl.classify("wiki/concepts/foo.md"), "full")
        self.assertEqual(wsl.classify("raw/branch-notes/feature-x.md"), "full")

    def test_docs_and_toplevel_links_only(self):
        self.assertEqual(wsl.classify("docs/superpowers/specs/x.md"), "links")
        self.assertEqual(wsl.classify("CLAUDE.md"), "links")
        self.assertEqual(wsl.classify("templates/concept-template.md"), "links")


class TestEscapedPipeInTable(unittest.TestCase):
    def test_escaped_pipe_alias_resolves(self):
        # 마크다운 표의 [[path\|alias]] — escaped pipe 를 split 으로 잘못 잘라 오탐하면 안 됨
        vp = {"raw/x/foo"}
        vb = {"foo": ["raw/x/foo"]}
        line = "| 2026 | [[raw/x/foo\\|alias-text]] | note |"
        f = wsl.check_c2(_doc(line), vp, vb, Path("/nonexistent"), {})
        self.assertNotIn("BROKEN_LINK", _codes(f))


class TestMarkdownLink(unittest.TestCase):
    def test_external_url_ok(self):
        f = wsl.check_c2(_doc("- [doc](https://example.com) ref"), set(), {}, Path("/x"), {}, "raw/a.md")
        self.assertNotIn("BROKEN_MD_LINK", _codes(f))

    def test_missing_outside_vault_flagged(self):
        f = wsl.check_c2(_doc("- [code](../../outside/X.java#L1) ref"),
                         set(), {}, Path("/nonexistent"), {}, "raw/branch-notes/b.md")
        self.assertIn("BROKEN_MD_LINK", _codes(f))

    def test_placeholder_flagged(self):
        f = wsl.check_c2(_doc("- [title](URL) ref"), set(), {}, Path("/nonexistent"), {}, "templates/t.md")
        self.assertIn("BROKEN_MD_LINK", _codes(f))

    def test_resolving_relative_ok(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "rules").mkdir()
            (root / "rules" / "x.md").write_text("x")
            vp, vb = wsl.build_vault_index(root)
            f = wsl.check_c2(_doc("- [x](rules/x.md)"), vp, vb, root, {}, "AGENTS.md")
            self.assertNotIn("BROKEN_MD_LINK", _codes(f))

    def test_codespan_md_link_ignored(self):
        f = wsl.check_c2(_doc("- `[title](URL)` 는 예시"), set(), {}, Path("/x"), {}, "templates/t.md")
        self.assertEqual(f, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
