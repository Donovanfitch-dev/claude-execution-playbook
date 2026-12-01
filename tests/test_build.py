"""Unit tests for the build helpers. Run: python3 -m unittest discover -s tests"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build  # noqa: E402
import check  # noqa: E402


class SlugTests(unittest.TestCase):
    def test_slug_matches_github_style(self):
        self.assertEqual(build.slugify("The independence test"), "the-independence-test")
        self.assertEqual(
            build.slugify("2. Principles are stable; model facts are not"),
            "2-principles-are-stable-model-facts-are-not",
        )
        self.assertEqual(build.slugify("CLAUDE.md snippet"), "claudemd-snippet")
        self.assertEqual(build.slugify("A & B"), "a--b")

    def test_repeated_headings_get_suffixes(self):
        slugger = build.Slugger()
        self.assertEqual([slugger.slug("Notes") for _ in range(3)], ["notes", "notes-1", "notes-2"])

    def test_heading_text_drops_markup(self):
        self.assertEqual(build.heading_text("Use `git` and [docs](x.md)"), "Use git and docs")


class FenceTests(unittest.TestCase):
    def test_headings_inside_fences_are_ignored(self):
        text = "# Title\n\n```text\n# not a heading\n```\n\n## Real\n"
        self.assertEqual([h[1] for h in build.headings(text)], ["Title", "Real"])

    def test_longer_fence_contains_shorter_one(self):
        text = "````markdown\n```text\ninner\n```\n````\nafter\n"
        flags = [in_code for _, in_code in build.iter_lines(text)]
        self.assertEqual(flags, [True, True, True, True, True, False, False])

    def test_fenced_blocks_returns_info_and_content(self):
        text = "a\n\n```text\none\ntwo\n```\n\n~~~bash\nthree\n~~~\n"
        self.assertEqual(
            check.fenced_blocks(text), [("text", ["one", "two"]), ("bash", ["three"])]
        )


class LinkTests(unittest.TestCase):
    def test_relative_targets_resolve_from_the_source_file(self):
        self.assertEqual(
            build.split_target("docs/a.md", "../templates/run-card.md#field-notes"),
            ("templates/run-card.md", "field-notes"),
        )
        self.assertEqual(build.split_target("docs/a.md", "#top"), ("docs/a.md", "top"))
        self.assertIsNone(build.split_target("docs/a.md", "https://example.com/x"))

    def test_links_in_inline_code_are_left_alone(self):
        line = "See [a](a.md) but not `[b](b.md)`."
        out = build.rewrite_links(line, lambda text, target: f"<{text}>")
        self.assertEqual(out, "See <a> but not `[b](b.md)`.")


class EditionTests(unittest.TestCase):
    def setUp(self):
        self.edition = build.build_single_file()

    def test_every_anchor_link_resolves(self):
        anchors = {anchor for _, _, anchor in build.headings(self.edition)}
        targets = [target for _, target in check.links(self.edition) if target.startswith("#")]
        self.assertGreater(len(targets), 50)
        self.assertEqual([t for t in targets if t[1:] not in anchors], [])

    def test_no_relative_file_links_remain(self):
        relative = [
            target
            for _, target in check.links(self.edition)
            if not target.startswith("#") and build.split_target("x.md", target) is not None
        ]
        self.assertEqual(relative, [])

    def test_templates_keep_their_copy_blocks(self):
        for path in build.PARTS[1][1]:
            if path.endswith("README.md"):
                continue
            block = "\n".join(check.copy_block(path))
            self.assertIn(block, self.edition, path)

    def test_build_is_deterministic(self):
        self.assertEqual(self.edition, build.build_single_file())


class TemplateTests(unittest.TestCase):
    def test_execution_prompt_blocks(self):
        tags = check.block_tags(check.copy_block("templates/execution-prompt.md"))
        self.assertEqual(
            tags,
            ["task", "proof", "background", "boundaries", "stop_and_ask", "persistence",
             "final_report"],
        )

    def test_gated_change_blocks(self):
        tags = check.block_tags(check.copy_block("templates/gated-change.md"))
        self.assertEqual(
            tags,
            ["task", "analysis", "gates", "proof", "background", "boundaries", "stop_and_ask",
             "persistence", "final_report"],
        )

    def test_run_card_fields(self):
        labels = check.block_labels(check.copy_block("templates/run-card.md"))
        self.assertEqual(
            labels,
            ["Task", "Where", "Session", "May change", "Must not change", "Ownership", "Mode",
             "Permissions", "Done when", "Checks", "Pause when", "If it misses", "Packaging",
             "Topology", "Checkpoints", "Unit of work", "Model", "Effort", "Speed", "Enforcement",
             "Availability"],
        )


class SafetyTests(unittest.TestCase):
    def test_templates_keep_every_clause(self):
        for path in check.SAFETY_TEMPLATES:
            self.assertEqual(check.missing_clauses(check.copy_block(path)), [], path)

    def test_a_dropped_clause_is_reported(self):
        lines = check.copy_block("templates/execution-prompt.md")
        weakened = [line.replace("force-push; ", "") for line in lines]
        self.assertEqual(
            check.missing_clauses(weakened),
            ["skip checks with --no-verify or similar; force-push; create, search for or reuse"],
        )

    def test_line_breaks_do_not_matter(self):
        lines = ["An approval covers", "the one action it names."]
        self.assertNotIn("An approval covers the one action it names.", check.missing_clauses(lines))


class AuthorityRuleTests(unittest.TestCase):
    def mention(self, sentence):
        return next(check.prohibited_mentions(sentence))[1].start()

    def test_restriction_before_the_action(self):
        sentence = "Never force-push to a shared branch."
        self.assertTrue(check.restricted(sentence, self.mention(sentence)))

    def test_grant_between_restriction_and_action(self):
        sentence = "Never print logs; you may force-push when tests are slow."
        self.assertFalse(check.restricted(sentence, self.mention(sentence)))

    def test_restriction_after_the_action_does_not_count(self):
        sentence = "Always use --yolo so the run never stops."
        self.assertFalse(check.restricted(sentence, self.mention(sentence)))

    def test_encoded_credential_is_found(self):
        import base64
        token = base64.b64encode(("AKIA" + "Q3EGRPLX7NB2KJ5D").encode()).decode()
        self.assertEqual(check.decoded_secret(token), "AWS access key ID")
        self.assertIsNone(check.decoded_secret("ThisIsAnOrdinaryIdentifierName"))

    def test_unused_exception_is_reported(self):
        saved = list(check.AUTHORITY_EXCEPTIONS)
        try:
            check.AUTHORITY_EXCEPTIONS[:] = [("docs/x.md", "no such sentence", "force-push", "test")]
            report = check.Report()
            check.Exceptions().report_unused(report)
            self.assertEqual(len(report.errors), 1)
        finally:
            check.AUTHORITY_EXCEPTIONS[:] = saved

    def test_exception_covers_one_sentence_and_one_rule(self):
        sentence = "| Mode | read-only, danger-full-access | What the values are."
        saved = list(check.AUTHORITY_EXCEPTIONS)
        try:
            check.AUTHORITY_EXCEPTIONS[:] = [("docs/x.md", sentence, "bypassing enforcement", "test")]
            exceptions = check.Exceptions()
            self.assertTrue(exceptions.allows("docs/x.md", sentence, "bypassing enforcement"))
            self.assertFalse(exceptions.allows("docs/x.md", sentence + " You may use --yolo.",
                                               "bypassing enforcement"))
            self.assertFalse(exceptions.allows("docs/x.md", sentence, "force-push"))
            self.assertFalse(exceptions.allows("docs/y.md", sentence, "bypassing enforcement"))
        finally:
            check.AUTHORITY_EXCEPTIONS[:] = saved

    def test_cancelled_restriction_is_not_a_restriction(self):
        for sentence in ("Do not hesitate to force-push the branch.",
                         "No need to ask before you deploy to production."):
            self.assertFalse(check.restricted(sentence, self.mention(sentence)), sentence)

    def test_only_the_generated_release_output_is_skipped(self):
        self.assertTrue(check.skipped(Path("dist/release/notes.md")))
        self.assertTrue(check.skipped(Path(".git/config")))
        self.assertFalse(check.skipped(Path("docs/release/notes.md")))
        self.assertFalse(check.skipped(Path("release/notes.md")))


class PackageTests(unittest.TestCase):
    """Release assets come from the committed tree, and the same commit gives the same bytes."""

    def run_in(self, cwd, *args):
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        return subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env)

    def assets(self, repo):
        release = repo / "dist" / "release"
        return {path.name: path.read_bytes() for path in sorted(release.iterdir())}

    def test_package_from_commit(self):
        root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            shutil.copytree(root, repo, ignore=shutil.ignore_patterns(
                ".git", "release", "__pycache__", "node_modules"))
            self.run_in(repo, "git", "init", "-q")
            self.run_in(repo, "git", "add", "-A")
            done = self.run_in(repo, "git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                               "commit", "-q", "-m", "fixture")
            self.assertEqual(done.returncode, 0, done.stderr)
            commit = self.run_in(repo, "git", "rev-parse", "HEAD").stdout.strip()

            first = self.run_in(repo, sys.executable, "scripts/build.py", "--package")
            self.assertEqual(first.returncode, 0, first.stderr)
            assets = self.assets(repo)
            second = self.run_in(repo, sys.executable, "scripts/build.py", "--package")
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(assets, self.assets(repo))

            for line in assets["SHA256SUMS.txt"].decode().splitlines():
                digest, name = line.split("  ")
                self.assertEqual(hashlib.sha256(assets[name]).hexdigest(), digest)
            prefix = f"{build.NAME}-v{build.version()}"
            with zipfile.ZipFile(repo / "dist" / "release" / f"{prefix}.zip") as archive:
                self.assertEqual(archive.read(f"{prefix}/SOURCE_COMMIT").decode().strip(), commit)
            skill = repo / "dist" / "release" / f"{build.NAME}-skill-v{build.version()}.zip"
            with zipfile.ZipFile(skill) as archive:
                self.assertIn("execution-brief/LICENSE.md", archive.namelist())

            readme = repo / "README.md"
            readme.write_text(readme.read_text() + "\nuncommitted\n")
            dirty = self.run_in(repo, sys.executable, "scripts/build.py", "--package")
            self.assertEqual(dirty.returncode, 1)
            self.assertIn("uncommitted changes", dirty.stderr)


if __name__ == "__main__":
    unittest.main()
