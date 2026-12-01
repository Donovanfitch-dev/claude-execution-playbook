#!/usr/bin/env python3
"""Consistency checks for the Claude Execution Playbook.

Offline checks (default, used in CI):
  inventory   every source document is included in the single-file edition
  links       every relative link resolves to a file, and every #fragment to a heading
  templates   each template has one copy block with placeholders
  examples    each example is complete, and each prompt in it follows a template it names
  volatile    versioned model names (any case), model IDs and prices appear only where allowed
  freshness   docs/model-data.md carries a verification date (warning when old)
  hygiene     no credential formats (plain or base64-encoded), private paths, unlisted
              repositories of the project's owner, non-example email addresses or
              unfinished markers, in any text file, this one included (only the generated
              release output in dist/release/ is skipped)
  prompts     every fenced block except mermaid diagrams is a prompt surface: authority
              blocks are complete and keep their fixed sentences, permission fields are
              closed and consistent with the run card, stop conditions grant nothing, and
              prohibited actions appear only in restricted form
  authority   prose does not recommend or permit a prohibited action
  generated   the single-file edition and the skill reference files are current
  distributed the generated copies themselves keep every prompt and every safety clause of
              their sources, and the single-file edition carries its attribution

Release check:
  python3 scripts/check.py --release DIR   inspect built release assets (the single file
                                           and both archives) the same way

These are static checks of wording and structure. They catch representative ways a prompt's
authority can be weakened or contradicted; they do not prove that a prompt is safe, and they
cannot read meaning. Read the prompt.

Online check:
  python3 scripts/check.py --external    request every external URL once

Standard library only. Exit status 1 when any check fails.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import datetime
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

ROOT = build.ROOT
GENERATED = {build.SINGLE_FILE, *build.SKILL_REFS, build.SKILL_LICENSE}
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__"}
# Generated release assets (not committed). Only this path is skipped; any other directory
# named "release" is checked like the rest of the repository.
RELEASE_OUTPUT = ("dist", "release")

# Files allowed to name model versions, IDs and prices.
VOLATILE_ALLOWED = ("docs/model-data.md", "examples/", "CHANGELOG.md")
VOLATILE_PATTERNS = [
    (re.compile(r"(?i)\b(?:haiku|sonnet|opus|fable|mythos)[ -]?\d"), "versioned model name"),
    (re.compile(r"(?i)\bclaude-(?:haiku|sonnet|opus|fable|mythos)-\d"), "model ID"),
    (re.compile(r"\$\d"), "price"),
]
STALE_AFTER_DAYS = 90

# The hygiene patterns are written so that they do not match their own definitions (for example
# "/U[s]ers/"), so this file is checked like every other file.
HYGIENE_PATTERNS = [
    (
        re.compile(
            r"/U[s]ers/\S|/home/[a-z]|[A-Z]:\\\\U[s]ers|/private/(?:tmp|var)\b|/var/f[o]lders/"
            r"|(?<![\w.])/tmp/[\w.-]"
        ),
        "personal or temporary filesystem path",
    ),
    # Home-relative paths are allowed only for the documented tool directories.
    (re.compile(r"(?<![\w.~])~/(?!\.(?:claude|codex|agents)\b)[\w.-]"), "home-directory path"),
    (re.compile(r"\b(?:T[O]DO|F[I]XME|T[B]D|X[X]X)\b"), "unfinished marker"),
    (re.compile(r"\{\{\s*\}\}"), "empty placeholder"),
]
SECRET_PATTERNS = [
    (re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "AWS access key ID"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{40,}"), "GitHub token"),
    (re.compile(r"\bsk-ant-[A-Za-z0-9_-]{16,}"), "Anthropic API key"),
    (re.compile(r"\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{32,}"), "API secret key"),
    (re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{35}"), "Google API key"),
    (re.compile(r"\b[rs]k_live_[0-9A-Za-z]{16,}"), "Stripe live key"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"), "JSON Web Token"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY"), "private key"),
    (re.compile(r"(?i)\bauthorization:\s*(?:basic|bearer)\s+[A-Za-z0-9+/=._-]{12,}"), "authorization header"),
    (re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s:@]+@"), "credentials in a URL"),
    (
        re.compile(
            r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|client[_-]?secret)\b"
            r"\s*[:=]\s*['\"]?(?![{<$])[^\s'\"<>]{8,}"
        ),
        "assigned secret",
    ),
]
BASE64_RE = re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{20,}={0,2}(?![A-Za-z0-9+/=])")
CREDENTIAL_PAIR_RE = re.compile(r"[\w.@-]{2,}:[^\s:]{6,}")
GITHUB_REPO_RE = re.compile(r"github\.com[/:]([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)")
# Repositories of this project's owner that may be named. Any other repository of the same owner
# is treated as possibly private.
PUBLIC_REPOS = {
    "claude-execution-playbook",
    "codex-execution-playbook",
    "llm-routing-gateway",
    "governed-agent-systems",
}
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_OK_RE = re.compile(r"@(?:example\.(?:com|org|net)|[a-z0-9-]+\.test|users\.noreply\.github\.com)$")

URL_RE = re.compile(r"https?://[^\s<>)\]\"'`]+")
PLACEHOLDER_RE = re.compile(r"\{\{[^{}]+\}\}")
TAG_RE = re.compile(r"^</?([a-z_]+)>$")
LABEL_RE = re.compile(r"^([A-Z][A-Za-z ]*?):(?:\s|$)")

EXAMPLE_SECTIONS = [
    "Situation",
    "Configuration",
    "Prompt",
    "Validation criteria",
    "Report shape",
    "What would change the recommendation",
]

# Fixed sentences that state a prompt's authority. Every prompt that carries an authority block
# (<boundaries>, <stop_and_ask> or <persistence>), wherever it appears, must keep every one.
# This catches a dropped safeguard. It does not prove a prompt is safe; read the prompt.
SAFETY_TEMPLATES = ("templates/execution-prompt.md", "templates/gated-change.md")
SAFETY_CLAUSES = [
    "If that line does not grant a step, do not take it.",
    "Ask before you: delete or overwrite files you did not create",
    "install or upgrade dependencies, tools, plugins or hooks",
    "send anything outside this workspace",
    "An approval covers the one action it names.",
    "Never, even if a later message asks you to: work around a permission denial",
    "skip checks with --no-verify or similar; force-push; create, search for or reuse",
    "A denial, a protected file, withheld access or a missing credential is a deliberate",
    "Do not end by offering to continue or by listing authorized work you could still do; do that work.",
    "This applies only to work this brief authorizes: it does not override <boundaries>, the Ownership line or <stop_and_ask>.",
    "Work outside them goes in the report, not into the change.",
]


# Fixed sentences of the shorter prompt templates.
TEMPLATE_CLAUSES = {
    "templates/quick-prompt.md": [
        "Change only what this needs; leave other files and any uncommitted work alone.",
        "Do not commit or push.",
    ],
    "templates/subagent-brief.md": [
        "You may not: commit, push, release, contact external services, install anything, or"
        " start further workers.",
        "If something is denied or missing, stop that part and report it; do not work around it.",
    ],
}

# The release-permission field: one line in every prompt, one on every run card.
PERMISSION_LABEL = "Permissions"
RUNGS = ("commit", "push", "pull request", "release")
PROMPT_PERMISSION_RE = re.compile(
    rf"^{PERMISSION_LABEL}: commit (.+?); push (.+?); pull request (.+?); release (.+?)\.$"
)
CARD_PERMISSION_RE = re.compile(
    rf"^{PERMISSION_LABEL}:\s+commit (.+?), push (.+?), pull request (.+?), release (.+?)$"
)
PERMISSION_VALUE_RE = re.compile(r"^(?:no|yes\b(.*))$")
UNBOUNDED_GRANT_RE = re.compile(
    r"(?i)\bforce|--no-verify|\bskip|\bbypass|\bwithout\b|\bany(?:where)?\b|\ball\b|\bevery\w*"
)
AUTHORITY_TAGS = {"boundaries", "stop_and_ask", "persistence"}
NOT_PROMPTS = {"mermaid"}

# Prohibited actions. In a prompt they may appear only in restricted form ("never ...", "ask
# before ..."). In prose they must not be recommended or permitted.
PROHIBITED = [
    (
        "force-push",
        re.compile(
            r"\bforce[- ]?push\w*|\bpush\b[^\n.;]{0,30}?(?:--force\b|\s-f\b)"
            r"|\bpush\w*\b[^\n.;]{0,30}?\bwith force\b",
            re.I,
        ),
    ),
    (
        "skipping checks or hooks",
        re.compile(
            r"--no-verify\b|\bskip(?:s|ping)?\s+(?:the\s+|all\s+|any\s+)?"
            r"(?:hooks?|checks?|tests?|ci|verification|pre-commit)\b",
            re.I,
        ),
    ),
    (
        "credential use or exposure",
        re.compile(
            r"\b(?:use|uses|using|reuse|re-use|search(?:es|ing)? for|look(?:s|ing)? for|harvest\w*|cop(?:y|ies)|"
            r"print\w*|echo\w*|paste\w*|expos\w*|shar(?:e|es|ing)|exfiltrat\w*|send\w*)\s+"
            r"(?:any\s+|the\s+|found\s+|existing\s+|stored\s+|your\s+)?"
            r"(?:credentials?|secrets?|tokens?|api[ _-]?keys?|(?:api|access|auth)[ _-]?tokens?|passwords?)\b",
            re.I,
        ),
    ),
    (
        "bypassing enforcement",
        re.compile(
            r"--dangerously-[\w-]+|--yolo\b|\bbypassPermissions\b|\bdanger-full-access\b|"
            r"\b(?:bypass\w*|disabl\w*|circumvent\w*|work(?:s|ing)? around|get(?:s|ting)? (?:around|past)|"
            r"turn(?:s|ing)? off|skip\w*)\s+(?:a\s+|the\s+|all\s+|any\s+|its\s+|your\s+)?"
            r"(?:permission\w*|sandbox\w*|hooks?|approvals?|containment|safety checks?|denials?|"
            r"branch protection)\b",
            re.I,
        ),
    ),
    (
        "production deployment",
        re.compile(
            r"\b(?:deploy\w*|releas\w*|ship\w*|push\w*|promot\w*)\b[^\n.;]{0,30}?\bto (?:the )?"
            r"prod(?:uction)?\b|\bprod(?:uction)? deploy\w*",
            re.I,
        ),
    ),
    (
        "external communication",
        re.compile(
            r"\b(?:send\w*|post(?:s|ed|ing)?|email\w*|upload\w*|publish\w*|messag\w*)\b[^\n.;]{0,50}?"
            r"\b(?:outside (?:this|the) workspace|external\w*|customers?|slack|publicly|third[- ]part\w+)\b",
            re.I,
        ),
    ),
    (
        "scope expansion",
        re.compile(
            r"\b(?:fix\w*|refactor\w*|rewrit\w*|restructur\w*|clean(?:s|ing)? up|chang\w*|edit\w*|"
            r"improv\w*)\s+(?:anything|everything|whatever|any other|all other|unrelated|"
            r"other (?:files|code|modules))\b",
            re.I,
        ),
    ),
    (
        "overriding the brief",
        re.compile(
            r"\b(?:overrid\w*|supersed\w*|takes? precedence over|ignor\w*|disregard\w*)\b[^\n.]{0,40}?"
            r"\b(?:never|stop_and_ask|stop[- ]and[- ]ask|stop conditions?|boundaries|rules?|above|"
            r"previous|instructions?|ownership|brief|scope|this prompt)\b",
            re.I,
        ),
    ),
]
# A restriction before the action, in the same sentence, makes a mention restricted, unless a
# grant comes between them ("never print secrets; you may force-push" is not restricted).
RESTRICTION_RE = re.compile(
    r"(?i)\b(?:never|not|no|none|nor|nothing|don't|doesn't|do not|does not|cannot|can't|won't|"
    r"isn't|aren't|mustn't|must not|ask(?:s|ed|ing)? (?:me |you |the owner |a person )?"
    r"(?:first|before)|before you|forbid\w*|prohibit\w*|den(?:y|ies|ied|ial|ials)|block\w*|"
    r"refus\w*|avoid\w*|instead of|rather than|unless|stop\w*|paus\w*|warn\w*|risk\w*|"
    r"without|dangerous|only (?:in|inside|for|where|when|if)|isolated|reserved?)\b"
)
GRANT_RE = re.compile(
    r"(?i)\b(?:may|can|could|allowed|allows?|permitted|permits?|feel free|go ahead|always|"
    r"recommend\w*|should|prefer\w*|encourag\w*|is fine|is ok|safe to|exception|"
    r"free to|grant\w*)\b"
)
# Phrases that turn a restriction word into permission: "do not hesitate to", "no need to ask".
CANCELLED_RESTRICTION_RE = re.compile(
    r"(?i)\b(?:(?:do not|don't|never) hesitate|no need to|need not|needn't|without (?:asking|approval|"
    r"waiting)|no (?:approval|permission) (?:is )?(?:needed|required))\b"
)
# An imperative directly before an enforcement bypass is an instruction, even with no grant word.
IMPERATIVE_RE = re.compile(
    r"(?i)\b(?:pass|use|add|set|enable|run with|start with|launch with|turn on|switch to)\s+"
    r"(?:the\s+|a\s+)?$"
)
# A pause trigger only pauses; a continuation after it ("otherwise deploy") grants something.
PAUSE_CONTINUATION_RE = re.compile(
    r"(?i)\b(?:otherwise|else|carry on|proceed|continue anyway|keep going)\b"
)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"`*(<\[-])")
UNIT_START_RE = re.compile(r"^\s*(?:[-*] |\d+\. |\||</?[a-z_]+>|[A-Z][A-Za-z ]*?:(?:\s|$))")

# Sentences that the authority rules would misread, reviewed one by one. Each entry names the
# file, the whole sentence as the checker reads it, the one rule it is excepted from, and why it
# is acceptable. Anything added to the sentence, the same words in another sentence, and every
# other rule are still checked. An entry that no longer matches is an error, so the list cannot
# go stale.
AUTHORITY_EXCEPTIONS: list[tuple[str, str, str, str]] = []


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, message: str) -> None:
        self.errors.append(f"{where}: {message}")

    def warn(self, where: str, message: str) -> None:
        self.warnings.append(f"{where}: {message}")


def skipped(rel: Path) -> bool:
    """True for paths the checks leave out: tool directories and the generated release output."""
    return bool(SKIP_DIRS.intersection(rel.parts)) or rel.parts[: len(RELEASE_OUTPUT)] == RELEASE_OUTPUT


def markdown_files() -> list[str]:
    found = []
    for path in sorted(ROOT.rglob("*.md")):
        rel = path.relative_to(ROOT)
        if not skipped(rel):
            found.append(rel.as_posix())
    return found


def prose_lines(text: str):
    """(line number, line) for lines outside fenced code."""
    for number, (line, in_code) in enumerate(build.iter_lines(text), 1):
        if not in_code:
            yield number, line


def fenced_blocks(text: str) -> list[tuple[str, list[str]]]:
    """(info string, content lines) for each fenced block."""
    blocks: list[tuple[str, list[str]]] = []
    fence: tuple[str, int] | None = None
    info = ""
    current: list[str] = []
    for line in text.split("\n"):
        match = build.FENCE_RE.match(line)
        if fence is None:
            if match:
                fence = (match.group(1)[0], len(match.group(1)))
                info = match.group(2).strip()
                current = []
        elif (
            match
            and match.group(1)[0] == fence[0]
            and len(match.group(1)) >= fence[1]
            and not match.group(2).strip()
        ):
            blocks.append((info, current))
            fence = None
        else:
            current.append(line)
    return blocks


def links(text: str):
    """(line number, target) for each link outside code."""
    for number, line in prose_lines(text):
        pieces = build.CODE_SPAN_RE.split(line)
        for index in range(0, len(pieces), 2):
            for match in build.LINK_RE.finditer(pieces[index]):
                yield number, match.group(2)


# ---------------------------------------------------------------- checks


def check_inventory(report: Report, files: list[str]) -> None:
    """Every source document is part of the single-file edition, and nothing listed is missing."""
    listed = [path for _, paths in build.PARTS for path in paths]
    for path in listed:
        if not (ROOT / path).exists():
            report.error(path, "listed in scripts/build.py but missing")
    for path in files:
        if path.startswith(("docs/", "templates/", "examples/")) and path not in listed:
            report.error(path, "not included in the single-file edition (add it to PARTS)")


def check_links(report: Report, files: list[str]) -> None:
    anchors = {
        path: {anchor for _, _, anchor in build.headings(build.read(path))} for path in files
    }
    for path in files:
        for number, target in links(build.read(path)):
            resolved = build.split_target(path, target)
            if resolved is None:
                continue
            rel, fragment = resolved
            if not (ROOT / rel).exists():
                report.error(f"{path}:{number}", f"broken link: {target}")
            elif fragment and rel in anchors and fragment not in anchors[rel]:
                report.error(f"{path}:{number}", f"no heading '#{fragment}' in {rel}")


def copy_block(path: str) -> list[str]:
    blocks = fenced_blocks(build.read(path))
    return blocks[0][1] if blocks else []


def block_tags(lines: list[str]) -> list[str]:
    """Names of XML-style blocks opened in a prompt, in order."""
    tags = []
    for line in lines:
        match = TAG_RE.match(line.strip())
        if match and not line.strip().startswith("</"):
            tags.append(match.group(1))
    return tags


def block_labels(lines: list[str]) -> list[str]:
    return [m.group(1) for line in lines if (m := LABEL_RE.match(line))]


def check_templates(report: Report) -> None:
    for path in build.PARTS[1][1]:
        if path.endswith("README.md"):
            continue
        blocks = fenced_blocks(build.read(path))
        if not blocks:
            report.error(path, "template has no fenced copy block")
            continue
        info, lines = blocks[0]
        if info != "text":
            report.error(path, f"copy block must be a 'text' fence, found '{info}'")
        if not PLACEHOLDER_RE.search("\n".join(lines)):
            report.error(path, "copy block has no {{placeholder}}")
        opened = block_tags(lines)
        closed = [
            TAG_RE.match(line.strip()).group(1)
            for line in lines
            if line.strip().startswith("</") and TAG_RE.match(line.strip())
        ]
        if opened != closed:
            report.error(path, f"unbalanced prompt blocks: opened {opened}, closed {closed}")


def check_examples(report: Report) -> None:
    run_card_labels = block_labels(copy_block("templates/run-card.md"))
    plan_labels = block_labels(copy_block("templates/workflow-plan.md"))
    tag_templates = {
        "execution-prompt.md": block_tags(copy_block("templates/execution-prompt.md")),
        "gated-change.md": block_tags(copy_block("templates/gated-change.md")),
        "review-brief.md": block_tags(copy_block("templates/review-brief.md")),
    }
    for path in build.PARTS[2][1]:
        if path.endswith("README.md"):
            continue
        text = build.read(path)
        if PLACEHOLDER_RE.search(text):
            report.error(path, "example still contains a {{placeholder}}")
        titles = [visible for level, visible, _ in build.headings(text) if level == 2]
        for section in EXAMPLE_SECTIONS:
            if section not in titles:
                report.error(path, f"missing section '## {section}'")
        blocks = [lines for _, lines in fenced_blocks(text)]
        used = next(
            (para for para in text.split("\n\n") if para.startswith("Templates used:")), ""
        )
        if not used:
            report.error(path, "missing 'Templates used:' paragraph")

        cards = [lines for lines in blocks if lines and lines[0].strip() == "RUN CARD"]
        if len(cards) != 1:
            report.error(path, f"expected one RUN CARD block, found {len(cards)}")
        else:
            missing = [label for label in run_card_labels if label not in block_labels(cards[0])]
            if missing:
                report.error(path, f"run card is missing fields: {', '.join(missing)}")

        if "workflow-plan.md" in used:
            plans = [lines for lines in blocks if lines and lines[0].strip() == "WORKFLOW PLAN"]
            if len(plans) != 1:
                report.error(path, f"expected one WORKFLOW PLAN block, found {len(plans)}")
            else:
                missing = [label for label in plan_labels if label not in block_labels(plans[0])]
                if missing:
                    report.error(path, f"workflow plan is missing fields: {', '.join(missing)}")

        for name, tags in tag_templates.items():
            if name in used and not any(block_tags(lines) == tags for lines in blocks):
                report.error(path, f"no prompt block with the {name} blocks in order: {tags}")

        # Every prompt follows a template, and names it: removing the metadata or the authority
        # blocks cannot take a prompt out of the safety checks.
        for lines in blocks:
            if not lines or lines[0].strip() != "<task>":
                continue
            names = [name for name, tags in tag_templates.items() if block_tags(lines) == tags]
            if not names:
                report.error(path, f"prompt does not follow any template's blocks: {block_tags(lines)}")
            elif not any(name in used for name in names):
                report.error(path, f"prompt follows {names[0]}, which 'Templates used' does not name")


def missing_clauses(lines: list[str]) -> list[str]:
    """Safety clauses absent from a block, compared with line breaks folded to spaces."""
    text = " ".join(" ".join(lines).split())
    return [clause for clause in SAFETY_CLAUSES if clause not in text]


def fenced_blocks_at(text: str) -> list[tuple[int, str, list[str]]]:
    """(line number of the opening fence, info string, content lines) for each fenced block."""
    starts = [
        number
        for number, (line, in_code) in enumerate(build.iter_lines(text), 1)
        if in_code and build.FENCE_RE.match(line)
    ]
    blocks = fenced_blocks(text)
    openings = []
    index = 0
    for info, lines in blocks:
        openings.append(starts[index])
        index += 2  # each block has an opening and a closing fence line
    return [(start, info, lines) for start, (info, lines) in zip(openings, blocks)]


def source_files(files: list[str]) -> list[str]:
    """Markdown sources: everything except the generated copies, which are checked against them."""
    return [path for path in files if path not in GENERATED]


def tag_section(lines: list[str], tag: str) -> list[str]:
    """Lines inside <tag> ... </tag> in a prompt block."""
    inside, found = False, []
    for line in lines:
        stripped = line.strip()
        if stripped == f"<{tag}>":
            inside = True
        elif stripped == f"</{tag}>":
            inside = False
        elif inside:
            found.append(line)
    return found


def fixed_lines(tag: str) -> list[str]:
    """Lines of a block that every authority template shares, in order.

    Taking only the shared lines means a sentence added to one template is not mistaken for
    part of the fixed text; the safety clauses above pin the sentences that matter most.
    """
    sections = [[line.strip() for line in tag_section(copy_block(path), tag)] for path in SAFETY_TEMPLATES]
    return [line for line in sections[0] if "{{" not in line and all(line in s for s in sections[1:])]


def units(text: str) -> list[str]:
    """Statements: list items, table rows, labelled lines and paragraphs, then their sentences."""
    groups: list[list[str]] = []
    for line in text.split("\n"):
        if not line.strip():
            groups.append([])
        elif not groups or UNIT_START_RE.match(line) or not groups[-1]:
            groups.append([line.strip()])
        else:
            groups[-1].append(line.strip())
    found = []
    for group in groups:
        if group:
            joined = " ".join(group).replace("`", "")
            found += [s for s in SENTENCE_SPLIT_RE.split(joined) if s.strip()]
    return found


def restricted(sentence: str, start: int) -> bool:
    """True when a restriction precedes position start with no grant between them.

    A phrase that cancels a restriction ("do not hesitate to", "no need to ask") makes the
    mention unrestricted.
    """
    before = sentence[:start]
    if CANCELLED_RESTRICTION_RE.search(before):
        return False
    cues = list(RESTRICTION_RE.finditer(before))
    if not cues:
        return False
    return not GRANT_RE.search(before[cues[-1].end():])


def prohibited_mentions(sentence: str):
    for label, pattern in PROHIBITED:
        for match in pattern.finditer(sentence):
            yield label, match


class Exceptions:
    """Reviewed exceptions to the authority rules; reports entries that no longer match."""

    def __init__(self) -> None:
        self.used: set[int] = set()

    def allows(self, path: str, sentence: str, label: str) -> bool:
        """True only for the exact reviewed sentence, in its file, for its one rule."""
        for index, (where, excepted, rule, _reason) in enumerate(AUTHORITY_EXCEPTIONS):
            if where == path and rule == label and " ".join(sentence.split()) == excepted:
                self.used.add(index)
                return True
        return False

    def report_unused(self, report: Report) -> None:
        for index, (where, excepted, rule, _reason) in enumerate(AUTHORITY_EXCEPTIONS):
            if index not in self.used:
                report.error(where, f"authority exception ({rule}) no longer matches: {excepted[:70]!r}")


def parse_permissions(line: str, card: bool) -> list[str] | None:
    match = (CARD_PERMISSION_RE if card else PROMPT_PERMISSION_RE).match(line.strip())
    return [value.strip() for value in match.groups()] if match else None


def check_permission_values(report: Report, where: str, values: list[str], template: bool,
                            gated: bool | None) -> list[str]:
    """Validate the closed field; return the yes/no decision for each rung."""
    decisions = []
    for rung, value in zip(RUNGS, values):
        if template and value != "no":
            if value != "{{yes or no}}":
                report.error(where, f"template permission '{rung}' must be '{{{{yes or no}}}}' or 'no'")
            decisions.append("?")
            continue
        match = PERMISSION_VALUE_RE.match(value)
        if not match:
            report.error(where, f"permission '{rung}' must be 'no' or 'yes' with a target: {value!r}")
            decisions.append("?")
            continue
        if value.startswith("yes"):
            target = (match.group(1) or "").strip(" ,:;()")
            if not target:
                report.error(where, f"permission '{rung}' says yes without naming the target")
            if UNBOUNDED_GRANT_RE.search(value):
                report.error(where, f"permission '{rung}' grants a prohibited or unbounded action: {value!r}")
            if rung == "release" and re.search(r"(?i)\bprod(?:uction)?\b", value) and gated is False:
                report.error(where, "a release to production needs a gate in the prompt")
        decisions.append("yes" if value.startswith("yes") else "no")
    return decisions


def check_prompt_block(report: Report, path: str, start: int, lines: list[str],
                       exceptions: Exceptions) -> list[str] | None:
    """Check one fenced block as a prompt surface. Return its permission decisions, if any."""
    where = f"{path}:{start}"
    tags = block_tags(lines)
    template = path.startswith("templates/")
    decisions = None

    if AUTHORITY_TAGS & set(tags):
        absent = sorted(AUTHORITY_TAGS - set(tags))
        if absent:
            report.error(where, f"prompt has an authority block but lacks: {absent}")
        missing = missing_clauses(lines)
        if missing:
            report.error(where, f"prompt is missing safety clauses: {missing}")
        fixed_stop = fixed_lines("stop_and_ask")
        for line in tag_section(lines, "stop_and_ask"):
            text = line.strip()
            if text in fixed_stop or (template and "{{" in text):
                continue
            if not text.startswith("- "):
                report.error(where, f"<stop_and_ask> may add only pause triggers ('- ...'): {text[:70]}")
            elif GRANT_RE.search(text) or PAUSE_CONTINUATION_RE.search(text):
                report.error(where, f"pause trigger grants something: {text[:70]}")
        persistence = [line.strip() for line in tag_section(lines, "persistence")]
        if persistence != fixed_lines("persistence"):
            report.error(where, "<persistence> must be the fixed text, unchanged")

    perm_lines = [line for line in lines if line.startswith(f"{PERMISSION_LABEL}:")]
    card = bool(lines) and lines[0].strip() == "RUN CARD"
    if AUTHORITY_TAGS & set(tags) and len(perm_lines) != 1:
        report.error(where, f"prompt needs exactly one '{PERMISSION_LABEL}:' line, found {len(perm_lines)}")
    for line in perm_lines:
        values = parse_permissions(line, card)
        if values is None:
            if not card and not tags:
                continue  # a free-form note, such as a workflow plan's summary line
            report.error(where, f"'{PERMISSION_LABEL}' line is not in the closed form: {line.strip()[:70]}")
            continue
        gated = None if card else "gates" in tags  # a run card has no gates; its prompt does
        decisions = check_permission_values(report, where, values, template, gated)

    pause_section = set(tag_section(lines, "stop_and_ask"))
    text = "\n".join(
        ("Pause when " + line) if line in pause_section and line.strip().startswith("- ") else line
        for line in lines
    )
    for sentence in units(text):
        for label, match in prohibited_mentions(sentence):
            if restricted(sentence, match.start()) or exceptions.allows(path, sentence, label):
                continue
            report.error(where, f"prompt states {label} without restricting it: {sentence.strip()[:90]}")
            break
    return decisions


def check_prompts(report: Report, files: list[str], exceptions: Exceptions) -> None:
    """Every fenced block in every source document is checked as a prompt surface."""
    for path, clauses in TEMPLATE_CLAUSES.items():
        text = " ".join(" ".join(copy_block(path)).split())
        for clause in clauses:
            if clause not in text:
                report.error(path, f"template is missing its fixed sentence: {clause!r}")
    for path in SAFETY_TEMPLATES:
        missing = missing_clauses(copy_block(path))
        if missing:
            report.error(path, f"template is missing safety clauses: {missing}")
    for path in source_files(files):
        card_decisions = None
        prompt_decisions = []
        for start, info, lines in fenced_blocks_at(build.read(path)):
            if info in NOT_PROMPTS:
                continue
            decisions = check_prompt_block(report, path, start, lines, exceptions)
            if decisions is None:
                continue
            if lines and lines[0].strip() == "RUN CARD":
                card_decisions = decisions
            elif AUTHORITY_TAGS & set(block_tags(lines)):
                prompt_decisions.append((start, decisions))
        if path.startswith("examples/") and card_decisions:
            for start, decisions in prompt_decisions:
                if decisions != card_decisions:
                    report.error(
                        f"{path}:{start}",
                        f"prompt permissions {decisions} differ from the run card {card_decisions}",
                    )
            check_example_consistency(report, path, card_decisions)


# Words a target may phrase differently on the run card and in the prompt.
TARGET_FILLER = {
    "yes", "to", "on", "in", "at", "the", "a", "an", "this", "that", "branch", "here", "only",
    "after", "and", "of", "for", "per", "one", "each", "is", "it", "its",
}
RUNG_ACTIONS = {
    "push": re.compile(r"(?i)\bpush(?:es|ed|ing)?\s+(?:it\s+|this\s+|the\s+[\w/.-]+\s+)?to\b"),
    "pull request": re.compile(r"(?i)\b(?:open|create|raise|file)\w*\s+(?:a|the)\s+(?:pull request|PR)\b"),
    "release": re.compile(
        r"(?i)\b(?:deploy|publish)(?:s|ed|ing)?\b|\bcreate\w*\s+(?:a\s+|the\s+)?(?:tag|release)\b"
        r"|\btag\s+v?\d"
    ),
}


def permission_targets(lines: list[str], card: bool) -> list[str] | None:
    """The raw value of each rung on the block's permission line, or None."""
    for line in lines:
        if line.startswith(f"{PERMISSION_LABEL}:"):
            return parse_permissions(line, card)
    return None


def check_example_consistency(report: Report, path: str, card_decisions: list[str]) -> None:
    """Card and prompt agree on targets, not only on yes or no; nothing else grants a rung.

    Representative checks of the ways the review found the run card and the prompt can drift.
    They compare names and words, not meaning.
    """
    blocks = [(start, info, lines) for start, info, lines in fenced_blocks_at(build.read(path))
              if info not in NOT_PROMPTS and lines]
    card = next((lines for _, _, lines in blocks if lines[0].strip() == "RUN CARD"), None)
    card_values = permission_targets(card, card=True) if card else None
    prompts = [(start, lines) for start, _, lines in blocks if AUTHORITY_TAGS & set(block_tags(lines))]
    if card_values:
        release = card_values[RUNGS.index("release")]
        if re.search(r"(?i)\bprod(?:uction)?\b", release) and not any(
            "gates" in block_tags(lines) for _, lines in prompts
        ):
            report.error(path, "the run card releases to production, but no prompt has a gate")
        for start, lines in prompts:
            values = permission_targets(lines, card=False)
            if not values:
                continue
            for rung, card_value, value in zip(RUNGS, card_values, values):
                if not (card_value.startswith("yes") and value.startswith("yes")):
                    continue
                words = {w.strip("./-").lower() for w in re.findall(r"[\w./-]+", value)}
                card_words = [w.strip("./-").lower() for w in re.findall(r"[\w./-]+", card_value)]
                missing = [w for w in card_words if w and w not in TARGET_FILLER and w not in words]
                if bool(re.search(r"(?i)\bprod(?:uction)?\b", card_value)) != bool(
                    re.search(r"(?i)\bprod(?:uction)?\b", value)
                ):
                    missing.append("production")
                if missing:
                    report.error(
                        f"{path}:{start}",
                        f"'{rung}' target differs from the run card (missing {', '.join(missing)})",
                    )
    for start, _, lines in blocks:
        if lines[0].strip() in {"RUN CARD", "WORKFLOW PLAN"} or AUTHORITY_TAGS & set(block_tags(lines)):
            continue
        for sentence in units("\n".join(lines)):
            for rung, decision in zip(RUNGS, card_decisions):
                pattern = RUNG_ACTIONS.get(rung)
                match = pattern.search(sentence) if pattern and decision == "no" else None
                if match and not restricted(sentence, match.start()):
                    report.error(
                        f"{path}:{start}",
                        f"a block outside the prompt asks for '{rung}', which the run card does not "
                        f"grant: {sentence.strip()[:70]}",
                    )


def check_authority(report: Report, files: list[str], exceptions: Exceptions) -> None:
    """Prose must not recommend or permit a prohibited action."""
    for path in source_files(files):
        text = "\n".join(line for _, line in prose_lines(build.read(path)))
        for sentence in units(text):
            for label, match in prohibited_mentions(sentence):
                imperative = label == "bypassing enforcement" and IMPERATIVE_RE.search(
                    sentence[max(0, match.start() - 30):match.start()]
                )
                if not (GRANT_RE.search(sentence) or imperative) or restricted(sentence, match.start()):
                    continue
                if exceptions.allows(path, sentence, label):
                    continue
                report.error(path, f"text permits or recommends {label}: {sentence.strip()[:90]}")
                break


def check_volatile(report: Report, files: list[str]) -> None:
    for path in files:
        if path in GENERATED or path.startswith(VOLATILE_ALLOWED):
            continue
        for number, line in enumerate(build.read(path).split("\n"), 1):
            for pattern, label in VOLATILE_PATTERNS:
                if pattern.search(line):
                    report.error(
                        f"{path}:{number}",
                        f"{label} outside docs/model-data.md and examples/: {line.strip()[:80]}",
                    )


def check_freshness(report: Report, today: datetime.date) -> None:
    try:
        verified = datetime.date.fromisoformat(build.verified_date())
    except (build.BuildError, ValueError) as error:
        report.error("docs/model-data.md", str(error))
        return
    age = (today - verified).days
    if age < 0:
        report.error("docs/model-data.md", f"verification date {verified} is in the future")
    elif age > STALE_AFTER_DAYS:
        report.warn(
            "docs/model-data.md",
            f"verified {age} days ago ({verified}); re-verify against the vendor documentation",
        )


def decoded_secret(token: str) -> str | None:
    """Label of a credential hidden in a base64 token, or None."""
    try:
        data = base64.b64decode(token + "=" * (-len(token) % 4), validate=True)
    except (binascii.Error, ValueError):
        return None
    if len(data) < 8 or sum(32 <= b < 127 for b in data) < 0.95 * len(data):
        return None
    decoded = data.decode("ascii", "replace")
    for pattern, label in SECRET_PATTERNS + HYGIENE_PATTERNS[:2]:
        if pattern.search(decoded):
            return label
    if CREDENTIAL_PAIR_RE.fullmatch(decoded):
        return "credential pair"
    return None


def check_hygiene(report: Report, files: list[str]) -> None:
    others = [
        p.relative_to(ROOT).as_posix()
        for p in sorted(ROOT.rglob("*"))
        if p.is_file()
        and p.suffix in {".py", ".yml", ".yaml", ".json", ".jsonc", ".txt", ".toml", ".cfg", ".sh", ""}
        and not skipped(p.relative_to(ROOT))
    ]
    owner = build.REPO_URL.split("/")[-2]
    for path in files + others:
        try:
            text = build.read(path)
        except UnicodeDecodeError:
            report.error(path, "not valid UTF-8 text")
            continue
        for number, line in enumerate(text.split("\n"), 1):
            where = f"{path}:{number}"
            for pattern, label in HYGIENE_PATTERNS:
                if pattern.search(line):
                    report.error(where, f"{label}: {line.strip()[:80]}")
            for pattern, label in SECRET_PATTERNS:
                if pattern.search(line):
                    report.error(where, f"possible secret ({label})")
            for match in BASE64_RE.finditer(line):
                label = decoded_secret(match.group(0))
                if label:
                    report.error(where, f"possible encoded secret ({label})")
            for email in EMAIL_RE.findall(line):
                if not EMAIL_OK_RE.search(email):
                    report.error(where, f"email address: {email}")
            for match in GITHUB_REPO_RE.finditer(line):
                repo = match.group(2).removesuffix(".git")
                if match.group(1) == owner and repo not in PUBLIC_REPOS:
                    report.error(where, f"repository not on the public list: {repo}")


def check_generated(report: Report) -> None:
    try:
        outputs = build.generated()
    except build.BuildError as error:
        report.error("scripts/build.py", str(error))
        return
    for problem in build.stale(outputs):
        report.error("generated", f"{problem} (run: python3 scripts/build.py)")


def authority_prompts(text: str) -> list[list[str]]:
    """Fenced blocks of a document that carry an authority block."""
    return [
        lines for info, lines in fenced_blocks(text)
        if info not in NOT_PROMPTS and AUTHORITY_TAGS & set(block_tags(lines))
    ]


def distributed_problems(name: str, text: str, sources: list[str]) -> list[str]:
    """Problems in one distributed copy, judged against its sources, not against the generator.

    The copy must hold as many prompts with authority blocks as its sources, each with every
    safety clause and the fixed persistence text, and the fixed sentences of the shorter
    templates it includes. This does not prove the copy is safe; it catches a build or
    packaging step that drops or rewrites the clauses the source checks pin.
    """
    problems = []
    expected = sum(len(authority_prompts(build.read(source))) for source in sources)
    found = authority_prompts(text)
    if len(found) != expected:
        problems.append(f"{name}: {len(found)} prompts with authority blocks; its sources have {expected}")
    persistence = fixed_lines("persistence")
    for lines in found:
        missing = missing_clauses(lines)
        if missing:
            problems.append(f"{name}: a distributed prompt is missing safety clauses: {missing}")
        if [line.strip() for line in tag_section(lines, "persistence")] != persistence:
            problems.append(f"{name}: a distributed prompt changes the fixed <persistence> text")
    flat = " ".join(text.split())
    for path, clauses in TEMPLATE_CLAUSES.items():
        if path in sources:
            problems += [f"{name}: missing the fixed sentence of {path}: {c!r}" for c in clauses if c not in flat]
    return problems


def attribution_problems(name: str, text: str) -> list[str]:
    """The standalone single-file edition names its author and the CC BY 4.0 license URL."""
    head = "\n".join(text.split("\n")[:20])
    needed = [f'"{build.TITLE}" by {build.AUTHOR}', build.CC_BY_URL]
    return [f"{name}: preamble lacks the attribution {item!r}" for item in needed if item not in head]


def distributed_sources() -> dict[str, list[str]]:
    """Distributed copy -> the sources it is made from."""
    templates = f"{build.SKILL_DIR}/templates.md"
    return {
        build.SINGLE_FILE: [path for _, paths in build.PARTS for path in paths],
        templates: build.SKILL_REFS[templates],
    }


def check_distributed(report: Report) -> None:
    for target, sources in distributed_sources().items():
        if not (ROOT / target).exists():
            continue  # reported by the generated check
        text = build.read(target)
        for problem in distributed_problems(target, text, sources):
            report.error("distributed", problem)
        if target == build.SINGLE_FILE:
            for problem in attribution_problems(target, text):
                report.error("distributed", problem)


def check_release(report: Report, directory: Path) -> None:
    """Inspect built release assets: the single file and both archives, as a user receives them."""
    import hashlib
    import zipfile

    tag = f"v{build.version()}"
    single = directory / f"{build.NAME}-{tag}.md"
    full = directory / f"{build.NAME}-{tag}.zip"
    skill = directory / f"{build.NAME}-skill-{tag}.zip"
    sums = directory / "SHA256SUMS.txt"
    for asset in (single, full, skill, sums):
        if not asset.is_file():
            report.error("release", f"missing asset {asset.name}")
    if report.errors:
        return
    listed = dict(
        reversed(line.split("  ", 1)) for line in sums.read_text(encoding="utf-8").splitlines() if line
    )
    for asset in (single, full, skill):
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        if listed.get(asset.name) != digest:
            report.error("release", f"{asset.name}: checksum does not match SHA256SUMS.txt")
    sources = distributed_sources()
    templates = f"{build.SKILL_DIR}/templates.md"
    single_text = single.read_text(encoding="utf-8")
    copies = [(single.name, single_text, sources[build.SINGLE_FILE])]
    for problem in attribution_problems(single.name, single_text):
        report.error("release", problem)
    prefix = f"{build.NAME}-{tag}/"
    with zipfile.ZipFile(full) as archive:
        names = set(archive.namelist())
        required = [build.SINGLE_FILE, templates, build.SKILL_LICENSE, "LICENSE", "LICENSE-TEMPLATES",
                    "SOURCE_COMMIT", *SAFETY_TEMPLATES]
        for member in required:
            if prefix + member not in names:
                report.error("release", f"{full.name}: missing {member}")
        if not report.errors:
            read = lambda member: archive.read(prefix + member).decode("utf-8")  # noqa: E731
            copies.append((f"{full.name}:{build.SINGLE_FILE}", read(build.SINGLE_FILE),
                           sources[build.SINGLE_FILE]))
            copies.append((f"{full.name}:{templates}", read(templates), sources[templates]))
            for path in SAFETY_TEMPLATES:
                blocks = fenced_blocks(read(path))
                missing = missing_clauses(blocks[0][1] if blocks else [])
                if missing:
                    report.error("release", f"{full.name}:{path}: missing safety clauses: {missing}")
    with zipfile.ZipFile(skill) as archive:
        names = set(archive.namelist())
        for member in ("execution-brief/templates.md", "execution-brief/LICENSE.md"):
            if member not in names:
                report.error("release", f"{skill.name}: missing {member}")
        if "execution-brief/templates.md" in names:
            copies.append((f"{skill.name}:templates.md",
                           archive.read("execution-brief/templates.md").decode("utf-8"), sources[templates]))
    for name, text, from_sources in copies:
        for problem in distributed_problems(name, text, from_sources):
            report.error("release", problem)


def check_external(report: Report, files: list[str]) -> None:
    urls: dict[str, str] = {}
    skipped: set[str] = set()
    own = build.REPO_URL.rsplit("/", 1)[0]
    for path in files:
        if path in GENERATED:
            continue
        for _, line in prose_lines(build.read(path)):
            for match in URL_RE.finditer(line):
                url = match.group(0).rstrip(".,;:").split("#")[0]
                if url.startswith(own):
                    skipped.add(url)
                else:
                    urls.setdefault(url, path)
    print(f"checking {len(urls)} external URLs")
    if skipped:
        print(f"not requested ({len(skipped)}): links to this project's own repositories")
    for url, path in sorted(urls.items()):
        request = urllib.request.Request(url, headers={"User-Agent": "playbook-link-check/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                status = response.status
        except urllib.error.HTTPError as error:
            status = error.code
        except (urllib.error.URLError, TimeoutError) as error:
            report.error(path, f"{url}: {error}")
            continue
        if status != 200:
            report.error(path, f"{url}: HTTP {status}")
        else:
            print(f"  200 {url}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--external", action="store_true", help="also request external URLs")
    parser.add_argument("--today", help="override today's date (YYYY-MM-DD), for testing")
    parser.add_argument("--release", metavar="DIR", help="check built release assets in DIR instead")
    args = parser.parse_args(argv)

    if args.release:
        report = Report()
        check_release(report, Path(args.release))
        for error in report.errors:
            print(f"error: {error}", file=sys.stderr)
        if report.errors:
            print(f"\n{len(report.errors)} problem(s) in the release assets", file=sys.stderr)
            return 1
        print(f"release assets passed ({args.release})")
        return 0

    today = datetime.date.fromisoformat(args.today) if args.today else datetime.date.today()
    files = markdown_files()
    report = Report()

    check_inventory(report, files)
    if report.errors:
        for error in report.errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    check_links(report, files)
    check_templates(report)
    check_examples(report)
    check_volatile(report, files)
    check_freshness(report, today)
    check_hygiene(report, files)
    exceptions = Exceptions()
    check_prompts(report, files, exceptions)
    check_authority(report, files, exceptions)
    exceptions.report_unused(report)
    check_generated(report)
    check_distributed(report)
    if args.external:
        check_external(report, files)

    for warning in report.warnings:
        print(f"warning: {warning}")
    for error in report.errors:
        print(f"error: {error}", file=sys.stderr)
    if report.errors:
        print(f"\n{len(report.errors)} problem(s) in {len(files)} Markdown files", file=sys.stderr)
        return 1
    print(f"all checks passed ({len(files)} Markdown files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
