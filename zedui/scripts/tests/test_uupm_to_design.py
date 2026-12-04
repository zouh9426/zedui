#!/usr/bin/env python3
"""Tests for zedui/scripts/uupm_to_design.py.

Stdlib-only unittest (no pytest). Python 3.8 compatible: no walrus, no
f-string '=' specifier. Assertions follow the *actual* script behavior,
not the docstring.

Run from the repo root:
    python3 -m unittest discover -s zedui/scripts/tests -v
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.dirname(HERE)  # zedui/scripts/
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import uupm_to_design as ud  # noqa: E402  (sys.path set above)

SCRIPT = os.path.join(SCRIPTS_DIR, "uupm_to_design.py")

# Colour used for the frontmatter-edit round-trip; distinct from every other
# colour in the fixture so sibling rows (ring/cta still #F59E0B) stay provable.
EDITED_ACCENT = "#7C3AED"


def _full_ds():
    """A complete, valid design-system dict (11 roles + extras + dials)."""
    return {
        "project_name": "ZedUI",
        "category": "utility",
        "colors": {
            "primary": "#0F172A",
            "on_primary": "#FFFFFF",
            "secondary": "#64748B",
            "accent": "#F59E0B",
            "background": "#F8FAFC",
            "foreground": "#0F172A",
            "muted": "#94A3B8",
            "border": "#E2E8F0",
            "destructive": "#EF4444",
            "ring": "#F59E0B",
            "cta": "#F59E0B",
            "text": "#111827",
            "notes": "probe note",
            "secondary_text": "#475569",
            "dark_background": "#0B1120",
            "dark_foreground": "#F1F5F9",
        },
        "typography": {
            "heading": "EB Garamond, Noto Serif SC",
            "body": "Inter, Noto Sans SC",
            "google_fonts_url": (
                "https://fonts.googleapis.com/css2?family=EB+Garamond"
                "&family=Inter&display=swap"
            ),
            "css_import": (
                "@import url('https://fonts.googleapis.com/css2?"
                "family=EB+Garamond&family=Inter&display=swap');"
            ),
            "mood": "calm",
            "best_for": "documentation",
        },
        "dials": {
            "variance": 3,
            "motion": 4,
            "density": 6,
            "variance_label": "balanced",
            "motion_label": "restrained",
            "density_label": "airy",
        },
        "spacing_scale": {
            "xs": "4px", "sm": "8px", "md": "12px", "lg": "16px",
            "xl": "24px", "2xl": "32px", "3xl": "64px",
        },
        "style": {
            "name": "Calm Minimal",
            "keywords": "calm, minimal",
            "best_for": "docs",
            "light_mode": "true",
            "dark_mode": "false",
            "performance": "high",
            "accessibility": "WCAG AA",
            "effects": "none",
        },
        "pattern": {
            "name": "Documentation",
            "sections": "nav, content, footer",
            "cta_placement": "top-right",
            "conversion": "signup",
            "color_strategy": "accent for actions",
        },
        "anti_patterns": "clutter\noverload",
        "decision_rules": {"rule1": "use accent sparingly"},
        "motion_snippet": {
            "Category": "fade",
            "Duration": "200ms",
            "Easing": "ease-out",
            "Do": "use for toasts",
            "Don't": "not for core nav",
            "Performance Notes": "GPU friendly",
        },
    }


def run_script(args, cwd=None):
    """Run the bridge script in a subprocess.

    Returns (returncode, stdout, stderr).
    """
    proc = subprocess.run(
        [sys.executable, SCRIPT] + args,
        capture_output=True,
        text=True,
        cwd=cwd,
    )
    return proc.returncode, proc.stdout, proc.stderr


def _write_json(tmpdir, ds=None, name="input.json"):
    data = {"design_system": ds if ds is not None else _full_ds()}
    path = os.path.join(tmpdir, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    return path


def _gen_md(tmpdir, extra_args=None, ds=None, name="DESIGN.md"):
    """JSON -> DESIGN.md with marketing dials; returns the MD path."""
    src = _write_json(tmpdir, ds=ds)
    out = os.path.join(tmpdir, name)
    args = [src, "-o", out, "--marketing-dials", "2,5,7"]
    if extra_args:
        args += extra_args
    rc, _so, se = run_script(args)
    if rc != 0:
        raise AssertionError("gen_md failed: %s" % se)
    return out


def _read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def _fm_and_body(text):
    """Split a generated DESIGN.md into (frontmatter, body).

    The frontmatter delimiter is a line that is exactly '---'. A naive
    text.split("---") is wrong: markdown table separator rows such as
    '|---|---|---|' also contain '---'.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("file does not start with '---'")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise AssertionError("frontmatter not closed")
    return "\n".join(lines[1:end]), "\n".join(lines[end + 1:])


class TestGoldenJsonToDesignMd(unittest.TestCase):
    """UUPM JSON -> DESIGN.md golden: frontmatter sections, 4 marker pairs,
    dial table."""

    def test_full_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            out = os.path.join(tmp, "DESIGN.md")
            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(
                [src, "-o", out, "--tokens-css", css,
                 "--marketing-dials", "2,5,7"])
            self.assertEqual(rc, 0, se)
            text = _read(out)

            # --- frontmatter sections ---
            fm, body = _fm_and_body(text)
            self.assertIn('name: "ZedUI Design System"', fm)
            # 11 roles present
            for role in ud.COLOR_ROLES:
                self.assertRegex(fm, r"\n  %s: \"#" % role)
            # extra tokens survive in the frontmatter
            self.assertIn('secondary_text: "#475569"', fm)
            self.assertIn('dark_background: "#0B1120"', fm)
            # typography section: heading/body/scale
            self.assertIn('fontFamily: "EB Garamond, Noto Serif SC"', fm)
            # no per-role fontSize: sizes derive from scale.2xl/scale.base by
            # convention (a second copy would go stale after a scale edit)
            self.assertNotIn("fontSize", fm)
            self.assertIn('    base: "16px"', fm)
            self.assertIn('    2xl: "32px"', fm)
            # rounded / spacing sections
            self.assertIn("rounded:", fm)
            self.assertIn('  none: "0px"', fm)
            self.assertIn('  md: "8px"', fm)
            self.assertIn("spacing:", fm)
            self.assertIn('  md: "12px"', fm)
            self.assertIn('  3xl: "64px"', fm)

            # --- 4 pairs of generated markers in the body ---
            for block in ("colors", "typography", "spacing", "rounded"):
                self.assertIn(
                    "<!-- zedui:generated:%s:start -->" % block, body)
                self.assertIn(
                    "<!-- zedui:generated:%s:end -->" % block, body)
            self.assertEqual(
                body.count("<!-- zedui:generated:"), 4 * 2)

            # --- dial table rows ---
            self.assertIn("| Marketing | 2 | 5 | 7 |", body)
            self.assertIn(
                "| Product | 3 (balanced) | 4 (restrained) | 6 (airy) |",
                body)

            # --- colors table has the 11 roles + extras ---
            self.assertIn("| accent | #F59E0B |", body)
            self.assertIn("| cta | #F59E0B |", body)
            self.assertIn("| secondary_text | #475569 |", body)

            # --- Components placeholder section present ---
            self.assertIn("## Components", body)

            # --- tokens.css also written ---
            self.assertTrue(os.path.exists(css))


class TestFromDesignTokensCss(unittest.TestCase):
    """DESIGN.md frontmatter -> tokens.css golden: var names/values."""

    def _prep(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        md = _gen_md(tmp.name)
        return tmp.name, md

    def test_golden_css_vars(self):
        tmp, md = self._prep()
        before = _read(md)
        css = os.path.join(tmp, "tokens.css")
        rc, _so, se = run_script(["--from-design", md, "--tokens-css", css])
        self.assertEqual(rc, 0, se)
        css_text = _read(css)

        self.assertIn("GENERATED FILE", css_text)
        self.assertIn("--accent: #F59E0B;", css_text)
        self.assertIn("--on-primary: #FFFFFF;", css_text)
        self.assertIn("--font-heading: EB Garamond, Noto Serif SC;", css_text)
        self.assertIn("--font-body: Inter, Noto Sans SC;", css_text)
        self.assertIn("--text-2xl: 32px;", css_text)
        self.assertIn("--radius-md: 8px;", css_text)
        self.assertIn("--space-md: 12px;", css_text)
        # underscore -> hyphen on colour extras
        self.assertIn("--secondary-text: #475569;", css_text)
        self.assertIn("--dark-background: #0B1120;", css_text)

        # a no-op re-sync must not rewrite the DESIGN.md
        after = _read(md)
        self.assertEqual(after, before)

    def test_from_design_requires_tokens_css(self):
        _tmp, md = self._prep()
        rc, _so, se = run_script(["--from-design", md])
        self.assertEqual(rc, 1)
        self.assertIn("requires --tokens-css", se)


class TestRoundTrip(unittest.TestCase):
    """Edit a frontmatter colour -> --from-design -> body table AND tokens.css
    reflect the new value; the ## Components human area is untouched."""

    def test_frontmatter_edit_propagates(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            # Human-maintained line inside ## Components.
            text = text.replace(
                "## Components\n\n",
                "## Components\n\nHUMAN-KEPT-LINE\n\n")
            # Edit only the frontmatter accent value.
            lines = text.splitlines()
            for i, ln in enumerate(lines):
                if ln.strip().startswith("accent:") and "|" not in ln:
                    lines[i] = '  accent: "%s"' % EDITED_ACCENT
                    break
            else:
                self.fail("frontmatter accent line not found")
            md_edited = os.path.join(tmp, "DESIGN.md")
            with open(md_edited, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines))

            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(
                ["--from-design", md_edited, "--tokens-css", css])
            self.assertEqual(rc, 0, se)

            _fm, body = _fm_and_body(_read(md_edited))
            # body colours table row updated...
            self.assertIn("| accent | %s |" % EDITED_ACCENT, body)
            # ...and siblings untouched
            self.assertIn("| ring | #F59E0B |", body)
            self.assertIn("| cta | #F59E0B |", body)
            # tokens.css updated
            self.assertIn("--accent: %s;" % EDITED_ACCENT, _read(css))
            # human section preserved byte-for-byte
            self.assertIn("HUMAN-KEPT-LINE", body)
            self.assertNotIn("%s|" % EDITED_ACCENT, body.replace(
                "| accent | %s |" % EDITED_ACCENT, ""))


class TestCjkFontStack(unittest.TestCase):
    """Font families containing a CJK font in a comma stack survive
    write + parse + round-trip."""

    def test_cjk_family_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            fm, body = _fm_and_body(text)
            self.assertIn(
                'fontFamily: "EB Garamond, Noto Serif SC"', fm)
            self.assertIn(
                'fontFamily: "Inter, Noto Sans SC"', fm)
            self.assertIn(
                "**Heading font**: EB Garamond, Noto Serif SC", body)
            self.assertIn("**Body font**: Inter, Noto Sans SC", body)

            # parse back the frontmatter directly
            parsed = ud.parse_design_frontmatter(text)
            self.assertEqual(
                parsed["typography"]["heading"]["fontFamily"],
                "EB Garamond, Noto Serif SC")
            self.assertEqual(
                parsed["typography"]["body"]["fontFamily"],
                "Inter, Noto Sans SC")

            # and the CSS value keeps the full comma stack
            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(
                ["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 0, se)
            css_text = _read(css)
            self.assertIn(
                "--font-heading: EB Garamond, Noto Serif SC;", css_text)
            self.assertIn("--font-body: Inter, Noto Sans SC;", css_text)


class TestMonoFontRole(unittest.TestCase):
    """typography.mono is an optional but first-class role: it flows
    JSON -> DESIGN.md frontmatter -> body generated block -> tokens.css, so
    code-heavy UIs can register their monospace stack in the SSOT instead of
    tripping design-system-font drift forever."""

    MONO = "ui-monospace, SF Mono, SFMono-Regular, Menlo, Consolas, monospace"

    def test_mono_string_flows_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = _full_ds()
            ds["typography"]["mono"] = self.MONO
            css = os.path.join(tmp, "tokens.css")
            md = _gen_md(tmp, extra_args=["--tokens-css", css], ds=ds)
            text = _read(md)
            fm, body = _fm_and_body(text)
            self.assertIn('fontFamily: "%s"' % self.MONO, fm)
            self.assertIn("**Mono font**: %s" % self.MONO, body)
            self.assertIn("--font-mono: %s;" % self.MONO, _read(css))

    def test_mono_dict_form_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = _full_ds()
            ds["typography"]["mono"] = {"fontFamily": self.MONO}
            md = _gen_md(tmp, ds=ds)
            self.assertIn('fontFamily: "%s"' % self.MONO, _read(md))

    def test_from_design_hand_added_mono_syncs(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            self.assertNotIn("Mono font", text)
            text = text.replace(
                '    fontFamily: "Inter, Noto Sans SC"\n',
                '    fontFamily: "Inter, Noto Sans SC"\n'
                '  mono:\n'
                '    fontFamily: "%s"\n' % self.MONO, 1)
            _write(md, text)
            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 0, se)
            self.assertIn("**Mono font**: %s" % self.MONO, _read(md))
            self.assertIn("--font-mono: %s;" % self.MONO, _read(css))

    def test_empty_mono_strict_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md).replace(
                '    fontFamily: "Inter, Noto Sans SC"\n',
                '    fontFamily: "Inter, Noto Sans SC"\n'
                '  mono:\n'
                '    fontFamily: ""\n', 1)
            _write(md, text)
            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(["--from-design", md, "--tokens-css", css])
            self.assertNotEqual(rc, 0)
            self.assertIn("mono", se)

    def test_no_mono_no_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            css = os.path.join(tmp, "tokens.css")
            md = _gen_md(tmp, extra_args=["--tokens-css", css])
            self.assertNotIn("mono", _read(md))
            self.assertNotIn("--font-mono", _read(css))


class TestQuotedKeyYamlBoundary(unittest.TestCase):
    """parse_design_frontmatter handles quoted keys, colons inside values,
    inline comments, and hex values that must not be clipped."""

    SAMPLE = (
        "---\n"
        "colors:\n"
        '  "20": "16px"\n'
        '  cta: "#0066FF" # inline comment\n'
        '  dark_primary: "#000000"\n'
        '  spacing_key: "4px,8px" # another # comment\n'
        "typography:\n"
        "  heading:\n"
        '    fontFamily: "EB Garamond, Noto Serif SC"\n'
        '  google_fonts_url: "https://fonts.googleapis.com/css2?family=EB+Garamond&family=Inter&display=swap"\n'
        "  scale:\n"
        '    base: "16px"\n'
        '    2xl: "32px"\n'
        "---\n"
    )

    def test_quoted_key_colon_url_inline_comment(self):
        r = ud.parse_design_frontmatter(self.SAMPLE)
        self.assertEqual(r["colors"]["20"], "16px")       # quoted key
        self.assertEqual(r["colors"]["cta"], "#0066FF")   # hex survives comment
        self.assertEqual(r["colors"]["dark_primary"], "#000000")
        self.assertEqual(r["colors"]["spacing_key"], "4px,8px")
        self.assertEqual(
            r["typography"]["google_fonts_url"],
            "https://fonts.googleapis.com/css2?family=EB+Garamond"
            "&family=Inter&display=swap")
        self.assertEqual(r["typography"]["scale"]["2xl"], "32px")

    def test_generated_frontmatter_parses_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            parsed = ud.parse_design_frontmatter(_read(md))
            self.assertEqual(parsed["colors"]["accent"], "#F59E0B")
            self.assertEqual(parsed["colors"]["secondary_text"], "#475569")
            self.assertEqual(
                parsed["typography"]["heading"]["fontFamily"],
                "EB Garamond, Noto Serif SC")
            self.assertEqual(parsed["rounded"]["md"], "8px")
            self.assertEqual(parsed["spacing"]["2xl"], "32px")

    def test_hex_value_not_clipped_as_comment(self):
        # '#' immediately followed by hex digits, quoted: not a comment.
        fm = "---\ncolors:\n  accent: \"#0066FF\"\n---\n"
        r = ud.parse_design_frontmatter(fm)
        self.assertEqual(r["colors"]["accent"], "#0066FF")


class TestExtraColorTokens(unittest.TestCase):
    """secondary_text / dark_* extra tokens survive frontmatter, body table
    and tokens.css."""

    def test_extra_tokens_survive_bridge(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            fm, body = _fm_and_body(text)
            self.assertIn('secondary_text: "#475569"', fm)
            self.assertIn('dark_background: "#0B1120"', fm)
            self.assertIn('dark_foreground: "#F1F5F9"', fm)
            self.assertIn("| secondary_text | #475569 |", body)
            self.assertIn("| dark_background | #0B1120 |", body)

            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(
                ["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 0, se)
            css_text = _read(css)
            self.assertIn("--secondary-text: #475569;", css_text)
            self.assertIn("--dark-background: #0B1120;", css_text)
            self.assertIn("--dark-foreground: #F1F5F9;", css_text)

            # body table still shows them after a re-sync
            after_body = _fm_and_body(_read(md))[1]
            self.assertIn("| secondary_text | #475569 |", after_body)

    def test_upstream_semantic_palette_fixture(self):
        """Fixture mirroring public UUPM upstream main @a38d04c (2026-08-13):
        16 semantic roles + legacy cta/text/on_cta + notes, with EMPTY
        strings for palette slots the palette did not fill. All 11 required
        roles are present, so strict mode must pass; valued extras must
        survive everywhere; empty extras must be dropped (not fail, not TBD).
        """
        ds = _full_ds()
        ds["colors"] = {
            "primary": "#F59E0B", "on_primary": "#0F172A",
            "secondary": "#FBBF24", "on_secondary": "#0F172A",
            "accent": "#8B5CF6", "on_accent": "#FFFFFF",
            "background": "#0F172A", "foreground": "#F8FAFC",
            "card": "#1E293B", "card_foreground": "#F8FAFC",
            "muted": "#272F42", "muted_foreground": "#94A3B8",
            "border": "#334155", "destructive": "#EF4444",
            "on_destructive": "",  # palette slot not filled -> dropped
            "ring": "#F59E0B",
            "cta": "#8B5CF6", "text": "#F8FAFC", "on_cta": "#FFFFFF",
            "notes": "Gold trust + purple tech",
        }
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp, ds=ds)
            text = _read(md)
            fm, body = _fm_and_body(text)
            # valued semantic extras survive the bridge
            self.assertIn('on_secondary: "#0F172A"', fm)
            self.assertIn('card_foreground: "#F8FAFC"', fm)
            self.assertIn("| muted_foreground | #94A3B8 |", body)
            # empty extras are dropped, not flagged, not TBD
            self.assertNotIn("on_destructive", fm)
            self.assertNotIn("on_destructive", body)
            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 0, se)
            css_text = _read(css)
            self.assertIn("--on-secondary: #0F172A;", css_text)
            self.assertIn("--card-foreground: #F8FAFC;", css_text)
            self.assertNotIn("on-destructive", css_text)


class TestCustomScales(unittest.TestCase):
    """--rounded/--type-scale custom ladders take effect; spacing stays driven
    by the JSON spacing_scale."""

    def test_custom_rounded_and_type_scale(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp, extra_args=[
                "--rounded", "0px,6px,10px",
                "--type-scale", "10px,12px,16px,22px,30px,42px,58px",
            ])
            text = _read(md)
            fm, body = _fm_and_body(text)

            # rounded ladder from the flag
            self.assertIn('  none: "0px"', fm)
            self.assertIn('  sm: "6px"', fm)
            self.assertIn('  md: "10px"', fm)
            self.assertIn("| none | 0px |", body)
            self.assertIn("| sm | 6px |", body)
            self.assertIn("| md | 10px |", body)

            # type scale from the flag: index 1 -> sm, index 5 -> 2xl
            self.assertIn('    sm: "12px"', fm)
            self.assertIn('    2xl: "42px"', fm)
            self.assertIn("| sm | 12px |", body)
            self.assertIn("| 2xl | 42px |", body)

            # spacing still driven by the JSON spacing_scale, not the flags
            self.assertIn('  md: "12px"', fm)
            self.assertIn('  2xl: "32px"', fm)
            self.assertIn("| md | 12px |", body)
            self.assertIn("| 2xl | 32px |", body)

            css = os.path.join(tmp, "tokens.css")
            rc, _so, se = run_script(
                ["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 0, se)
            css_text = _read(css)
            self.assertIn("--radius-sm: 6px;", css_text)
            self.assertIn("--radius-md: 10px;", css_text)
            self.assertIn("--text-sm: 12px;", css_text)
            self.assertIn("--text-2xl: 42px;", css_text)
            self.assertIn("--space-md: 12px;", css_text)
            self.assertNotIn("--space-md: 10px;", css_text)


class TestDials(unittest.TestCase):
    """CLI/JSON dial range checks, missing-marketing strict failure and the
    --allow-incomplete TBD escape hatch."""

    def test_cli_dial_zero_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            rc, _so, se = run_script(
                [src, "-o", os.path.join(tmp, "d0.md"),
                 "--marketing-dials", "0,4,8"])
            self.assertEqual(rc, 2)  # argparse error
            self.assertIn("between 1 and 10", se)

    def test_cli_dial_eleven_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            rc, _so, se = run_script(
                [src, "-o", os.path.join(tmp, "d11.md"),
                 "--marketing-dials", "11,4,8"])
            self.assertEqual(rc, 2)
            self.assertIn("between 1 and 10", se)

    def test_json_fallback_dial_out_of_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = _full_ds()
            ds["dials"]["variance"] = 11
            src = _write_json(tmp, ds=ds)
            rc, _so, se = run_script(
                [src, "-o", os.path.join(tmp, "j11.md"),
                 "--marketing-dials", "3,4,8"])
            self.assertEqual(rc, 1)
            self.assertIn("JSON dials values must be between 1 and 10", se)
            self.assertFalse(os.path.exists(os.path.join(tmp, "j11.md")))

    def test_missing_marketing_dials_strict_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = _full_ds()
            ds.pop("dials")
            src = _write_json(tmp, ds=ds)
            out = os.path.join(tmp, "nodials.md")
            rc, _so, se = run_script([src, "-o", out])
            self.assertEqual(rc, 1)
            self.assertIn("marketing dials missing", se)
            self.assertFalse(os.path.exists(out))

    def test_allow_incomplete_writes_tbd_dials(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = _full_ds()
            ds.pop("dials")
            src = _write_json(tmp, ds=ds)
            out = os.path.join(tmp, "tbd.md")
            rc, _so, se = run_script(
                [src, "-o", out, "--allow-incomplete"])
            self.assertEqual(rc, 0, se)
            _fm, body = _fm_and_body(_read(out))
            self.assertIn("| Marketing | TBD | TBD | TBD |", body)
            self.assertIn("| Product | TBD | TBD | TBD |", body)


class TestIncompleteJson(unittest.TestCase):
    """{} fails closed (exit 1, no file) unless --allow-incomplete."""

    def test_empty_strict_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "empty.json")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write("{}")
            out = os.path.join(tmp, "DESIGN.md")
            rc, _so, se = run_script([src, "-o", out])
            self.assertEqual(rc, 1)
            self.assertIn("incomplete design system", se)
            self.assertFalse(os.path.exists(out))

    def test_empty_allow_incomplete_lands_tbd(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "empty.json")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write("{}")
            out = os.path.join(tmp, "DESIGN.md")
            rc, _so, se = run_script(
                [src, "-o", out, "--allow-incomplete"])
            self.assertEqual(rc, 0, se)
            text = _read(out)
            self.assertIn('name: "TBD Design System"', text)
            fm, body = _fm_and_body(text)
            self.assertIn('  primary: "TBD"', fm)
            self.assertIn("| Marketing | TBD | TBD | TBD |", body)
            # the whole colour ladder is TBD placeholders
            for role in ud.COLOR_ROLES:
                self.assertIn("| %s | TBD |" % role, body)


class TestValidationErrors(unittest.TestCase):
    """Short type scale, illegal CSS key, and pre-marker DESIGN.md all fail
    with clear errors."""

    def test_short_type_scale_strict_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            rc, _so, se = run_script(
                [src, "-o", os.path.join(tmp, "short.md"),
                 "--type-scale", "12px,14px,16px,20px,24px",
                 "--marketing-dials", "2,5,7"])
            self.assertEqual(rc, 1)
            self.assertIn("scale.2xl", se)
            self.assertFalse(os.path.exists(os.path.join(tmp, "short.md")))

    def test_from_design_missing_color_role_fails(self):
        """Phase 3 hand edits face the SAME contract strength as Phase 0:
        deleting a required color from the frontmatter must block re-sync."""
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            self.assertIn('  accent: "#F59E0B"', text)
            _write(md, text.replace('  accent: "#F59E0B"\n', ""))
            rc, _so, se = run_script(
                ["--from-design", md, "--tokens-css", os.path.join(tmp, "t.css")])
            self.assertEqual(rc, 1)
            self.assertIn("colors.accent", se)

    def test_from_design_missing_base_step_fails(self):
        """Dropping scale.base from the frontmatter must block re-sync
        (heading/body sizes derive from scale.2xl / scale.base)."""
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            self.assertIn('    base: "16px"', text)
            _write(md, text.replace('    base: "16px"\n', ""))
            rc, _so, se = run_script(
                ["--from-design", md, "--tokens-css", os.path.join(tmp, "t.css")])
            self.assertEqual(rc, 1)
            self.assertIn("scale.base", se)

    def test_from_design_five_step_scale_fails(self):
        """base+2xl alone are not enough: a hand-shrunk 5-step ladder that
        still contains both must be rejected (< 6 steps)."""
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            text = _read(md)
            for gone in ('    xs: "12px"\n', '    sm: "14px"\n',
                         '    xl: "24px"\n', '    3xl: "40px"\n'):
                self.assertIn(gone, text)
                text = text.replace(gone, "")
            _write(md, text)
            rc, _so, se = run_script(
                ["--from-design", md, "--tokens-css", os.path.join(tmp, "t.css")])
            self.assertEqual(rc, 1)
            self.assertIn("at least 6", se)

    def test_invalid_css_key_from_design_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            lines = _read(md).splitlines()
            injected = []
            done = False
            for ln in lines:
                injected.append(ln)
                if not done and ln.strip() == "colors:":
                    injected.append('  secondary text: "#475569"')
                    done = True
            bad = os.path.join(tmp, "badkey.md")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write("\n".join(injected))
            rc, _so, se = run_script(
                ["--from-design", bad, "--tokens-css",
                 os.path.join(tmp, "badkey.css")])
            self.assertEqual(rc, 1)
            self.assertIn(
                "invalid token key for a CSS custom property", se)

    def test_missing_markers_from_design_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            stripped = re.sub(
                r"^\s*<!-- zedui:generated:[^>]*-->\s*$", "",
                _read(md), flags=re.M)
            old = os.path.join(tmp, "nomarker.md")
            with open(old, "w", encoding="utf-8") as fh:
                fh.write(stripped)
            rc, _so, se = run_script(
                ["--from-design", old, "--tokens-css",
                 os.path.join(tmp, "nomarker.css")])
            self.assertEqual(rc, 1)
            self.assertIn(
                "generated block markers for 'colors' not found", se)


class TestAtomicWriteAndForce(unittest.TestCase):
    """Existing output refuses to overwrite unless --force."""

    def test_existing_output_requires_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            out = os.path.join(tmp, "DESIGN.md")
            with open(out, "w", encoding="utf-8") as fh:
                fh.write("OLD-CONTENT")
            rc, _so, se = run_script(
                [src, "-o", out, "--marketing-dials", "2,5,7"])
            self.assertEqual(rc, 1)
            self.assertIn("output file already exists", se)
            self.assertEqual(_read(out), "OLD-CONTENT")  # untouched

            rc, _so, se = run_script(
                [src, "-o", out, "--marketing-dials", "2,5,7", "--force"])
            self.assertEqual(rc, 0, se)
            self.assertTrue(_read(out).startswith("---"))

    def test_tokens_css_always_overwritten(self):
        # tokens.css is a build artifact: no existence check.
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            out = os.path.join(tmp, "DESIGN.md")
            css = os.path.join(tmp, "tokens.css")
            with open(css, "w", encoding="utf-8") as fh:
                fh.write("OLD-CSS")
            rc, _so, se = run_script(
                [src, "-o", out, "--tokens-css", css,
                 "--marketing-dials", "2,5,7"])
            self.assertEqual(rc, 0, se)
            self.assertNotEqual(_read(css), "OLD-CSS")
            self.assertIn("--accent: #F59E0B;", _read(css))

    def test_generate_rejects_normalized_output_alias_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            out = os.path.join(tmp, "DESIGN.md")
            alias = os.path.join(tmp, ".", "DESIGN.md")
            rc, _, err = run_script([src, "-o", out, "--tokens-css", alias,
                                     "--marketing-dials", "2,5,7"])
            self.assertEqual(rc, 1, err)
            self.assertIn("must refer to different files", err)
            self.assertFalse(os.path.exists(out))

    def test_generate_rejects_one_output_as_other_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            out = os.path.join(tmp, "DESIGN.md")
            rc, _, err = run_script([src, "-o", out, "--tokens-css", os.path.join(out, "tokens.css"),
                                     "--marketing-dials", "2,5,7"])
            self.assertEqual(rc, 1, err)
            self.assertIn("may be a parent directory", err)
            self.assertFalse(os.path.lexists(out))

    def test_sync_rejects_same_file_and_existing_link_aliases(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            original = _read(md)
            aliases = [md]
            for link, name in ((os.link, "hard.css"), (os.symlink, "sym.css")):
                alias = os.path.join(tmp, name)
                try:
                    link(md, alias)
                except OSError:
                    continue
                aliases.append(alias)
            for path in aliases:
                with self.subTest(path=path):
                    rc, _, err = run_script(["--from-design", md, "--tokens-css", path])
                    self.assertEqual(rc, 1, err)
                    self.assertIn("must refer to different files", err)
                    self.assertEqual(_read(md), original)

    def test_directory_css_fails_without_publishing_new_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            changed = _read(md).replace('accent: "#F59E0B"', 'accent: "#112233"', 1)
            _write(md, changed)
            css = os.path.join(tmp, "styles")
            os.mkdir(css)
            rc, _, err = run_script(["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 1, err)
            self.assertIn("output must be a file", err)
            self.assertEqual(_read(md), changed)
            self.assertTrue(os.path.isdir(css))

    def test_sync_restores_css_when_document_replacement_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            changed = _read(md).replace('accent: "#F59E0B"', 'accent: "#112233"', 1)
            _write(md, changed)
            css = os.path.join(tmp, "custom.css")
            replace = os.replace

            def fail_document(source, destination):
                if destination == md:
                    self.assertIn("--accent: #112233;", _read(css))
                    raise PermissionError("injected document replacement failure")
                return replace(source, destination)

            for original in ("original CSS", None):
                with self.subTest(original=original):
                    if original is not None:
                        _write(css, original)
                    else:
                        os.unlink(css)
                    err = StringIO()
                    with patch.object(ud.os, "replace", side_effect=fail_document), redirect_stderr(err):
                        with self.assertRaises(SystemExit) as ctx:
                            ud.main(["--from-design", md, "--tokens-css", css])
                    self.assertEqual(ctx.exception.code, 1)
                    self.assertIn("injected document replacement failure", err.getvalue())
                    self.assertEqual(_read(md), changed)
                    if original is None:
                        self.assertFalse(os.path.lexists(css))
                    else:
                        self.assertEqual(_read(css), original)
                    self.assertFalse(any(name.startswith(".zedui-") for name in os.listdir(tmp)))

    def test_generate_removes_new_parent_dirs_after_failed_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = _write_json(tmp)
            out = os.path.join(tmp, "docs", "nested", "DESIGN.md")
            css = os.path.join(tmp, "static", "nested", "tokens.css")
            replace = os.replace

            def fail_document(source, destination):
                if destination == out:
                    raise PermissionError("injected document replacement failure")
                replace(source, destination)

            with patch.object(ud.os, "replace", side_effect=fail_document), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit):
                    ud.main([src, "-o", out, "--tokens-css", css, "--marketing-dials", "2,5,7"])
            self.assertFalse(os.path.exists(os.path.join(tmp, "docs")))
            self.assertFalse(os.path.exists(os.path.join(tmp, "static")))

    def test_sync_preserves_concurrent_css_and_leaves_document_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            changed = _read(md).replace('accent: "#F59E0B"', 'accent: "#112233"', 1)
            _write(md, changed)
            for timing, error in (("after CSS", "immediately after replacement"),
                                  ("before document", "during synchronization")):
                with self.subTest(timing=timing), tempfile.TemporaryDirectory(dir=tmp) as css_root:
                    css = os.path.join(css_root, "tokens.css")
                    other = os.path.join(css_root, "other.css")
                    _write(css, "original CSS")
                    _write(other, "concurrent CSS")
                    replace = os.replace

                    def concurrent_css(source, destination):
                        if timing == "before document" and destination == md and os.path.isfile(other):
                            replace(other, css)
                        replace(source, destination)
                        if timing == "after CSS" and destination == css:
                            replace(other, css)

                    err = StringIO()
                    with patch.object(ud.os, "replace", side_effect=concurrent_css), redirect_stderr(err):
                        with self.assertRaises(SystemExit):
                            ud.main(["--from-design", md, "--tokens-css", css])
                    self.assertIn(error, err.getvalue())
                    self.assertEqual(_read(md), changed)
                    self.assertEqual(_read(css), "concurrent CSS")
                    backup, = [name for name in os.listdir(css_root) if name.startswith(".zedui-")]
                    self.assertEqual(_read(os.path.join(css_root, backup, "original")), "original CSS")

    def test_sync_detects_linked_design_target_changed_after_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = _gen_md(tmp, name="approved.md")
            md = os.path.join(tmp, "DESIGN.md")
            css = os.path.join(tmp, "tokens.css")
            try:
                os.symlink(original, md)
            except OSError as error:
                self.skipTest("symlinks unavailable: %s" % error)
            before = _read(original)
            _write(css, "original CSS")
            render_css = ud.build_tokens_css

            def edit_source(*args, **kwargs):
                _write(original, before.replace('accent: "#F59E0B"', 'accent: "#112233"', 1))
                return render_css(*args, **kwargs)

            err = StringIO()
            with patch.object(ud, "build_tokens_css", side_effect=edit_source), redirect_stderr(err):
                with self.assertRaises(SystemExit):
                    ud.main(["--from-design", md, "--tokens-css", css])
            self.assertIn("output changed during synchronization", err.getvalue())
            self.assertTrue(os.path.islink(md))
            self.assertIn('accent: "#112233"', _read(original))
            self.assertEqual(_read(css), "original CSS")

    def test_sync_preserves_manual_crlf_and_refuses_overlapping_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = _gen_md(tmp)
            css = os.path.join(tmp, "tokens.css")
            _write(md, _read(md).replace('accent: "#F59E0B"', 'accent: "#112233"', 1))
            with open(md, "rb+") as fh:
                text = fh.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n") + b"\r\nKept manually"
                fh.seek(0)
                fh.write(text)
                fh.truncate()
            rc, _, err = run_script(["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 0, err)
            with open(md, "rb") as fh:
                synced = fh.read()
            self.assertIn(b"| accent | #112233 |\r\n", synced)
            self.assertTrue(synced.endswith(b"\r\nKept manually"))
            end = b"<!-- zedui:generated:colors:end -->\r\n"
            broken = synced.replace(end, b"", 1).replace(
                b"<!-- zedui:generated:typography:start -->\r\n",
                b"<!-- zedui:generated:typography:start -->\r\n" + end, 1)
            with open(md, "wb") as fh:
                fh.write(broken)
            rc, _, err = run_script(["--from-design", md, "--tokens-css", css])
            self.assertEqual(rc, 1, err)
            self.assertIn("markers overlap", err)
            with open(md, "rb") as fh:
                self.assertEqual(fh.read(), broken)


if __name__ == "__main__":
    unittest.main()
