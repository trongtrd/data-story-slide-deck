"""Regression tests for the independent P7 review; all writes stay in temporary folders."""
import contextlib
import copy
from datetime import date
import importlib.util
import io
import json
import re
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '40_plugin/scripts'))
import yaml
from pptx.enum.dml import MSO_FILL
from pptx.oxml.ns import qn
import chart_marks
import deckctl
import g3_draft
import html_renderer
import pptx_renderer
import source_trace
import validate_spec
from spec_digest import file_sha256

loader = importlib.util.spec_from_file_location('pai_installer', ROOT / '40_plugin/install.py')
installer = importlib.util.module_from_spec(loader)
loader.loader.exec_module(installer)

def content_slides(deck):
    """D-075: the deck's slides after the unnumbered title slide, so position i is spec slide i."""
    from pptx import Presentation
    prs = deck if hasattr(deck, 'slides') else Presentation(str(deck))
    return [sl for sl in prs.slides if not any(sh.name == 'pai:deck_title' for sh in sl.shapes)]


class ReviewRegressions(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_review_test_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name) / 'workspace'
        self.work.mkdir()
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def fixture(self):
        shutil.copytree(ROOT / '50_evals/runs/bench_en_coffee_two_tier', self.work, dirs_exist_ok=True)
        return self.work / 'artifacts/slide_spec.yaml'

    def text_source(self, content):
        (self.work / 'inputs').mkdir()
        (self.work / 'inputs/report.md').write_text(content, encoding='utf-8')
        return validate_spec.SourceResolver(self.work / 'inputs')

    def test_text_scope_and_sign(self):
        r = self.text_source('# Revenue\nRevenue is 100.\n# Costs\nCosts are 50.\n')
        self.assertEqual(r.check('report.md!Revenue', 100, '', None)[0], 'ok')
        self.assertEqual(r.check('report.md!Costs', 100, '', None)[0], 'error')
        self.assertEqual(r.check('report.md!Revenue', -100, '', None)[0], 'error')
        self.assertEqual(r.check('report.md!Missing', 100, '', None)[0], 'error')

    def test_duplicate_heading_is_not_evidence(self):
        r = self.text_source('# Costs\n50\n# Costs\n100\n')
        self.assertEqual(r.check('report.md!Costs', 50, '', None)[0], 'error')

    def test_subsection_and_signed_value(self):
        r = self.text_source('# Results\n## Change\nChange is -50.\n# Other\n100\n')
        self.assertEqual(r.check('report.md!Results', -50, '', None)[0], 'ok')
        self.assertEqual(r.check('report.md!Results', 100, '', None)[0], 'error')

    def test_exact_line_and_unit_factor(self):
        r = self.text_source('Revenue is 1000.\nCosts are 50.\n')
        self.assertEqual(r.check('report.md!Revenue is 1000.', 1, '', None, .001)[0], 'ok')

    def test_build_missing_upstream_preserves_existing_output(self):
        self.fixture()
        (self.work / 'artifacts/context_brief.md').unlink()
        output = self.work / 'output/presentation.pptx'
        digest = file_sha256(output)
        self.assertEqual(deckctl.cmd_build(self.work, False, skip_qa=True), 1)
        self.assertEqual(file_sha256(output), digest)

    def pending_g4_fixture(self):
        path = self.fixture()
        spec = yaml.safe_load(path.read_text(encoding='utf-8'))
        spec['g4_review_audit']['status'] = 'pending'
        path.write_text(yaml.safe_dump(spec), encoding='utf-8')

    def test_rebuild_keeps_deck_edited_after_last_build(self):
        # D-062 R1: a .pptx changed in PowerPoint since the last build is copied aside, never silently overwritten
        self.pending_g4_fixture()
        out = self.work / 'output'
        self.assertEqual(deckctl.cmd_build(self.work, False, skip_qa=True), 0)
        self.assertIn('presentation.pptx', deckctl.recorded_outputs(out))
        self.assertEqual(deckctl.cmd_build(self.work, False, skip_qa=True), 0)
        self.assertEqual(list(out.glob('*.edited-*')), [])
        deck = out / 'presentation.pptx'
        deck.write_bytes(deck.read_bytes() + b'user edit')
        edited = file_sha256(deck)
        self.assertEqual(deckctl.cmd_build(self.work, False, skip_qa=True), 0)
        kept = list(out.glob('presentation.edited-*.pptx'))
        self.assertEqual(len(kept), 1)
        self.assertEqual(file_sha256(kept[0]), edited)
        self.assertEqual(deckctl.recorded_outputs(out)['presentation.pptx'], file_sha256(deck))

    def test_first_build_without_manifest_keeps_nothing(self):
        self.pending_g4_fixture()
        out = self.work / 'output'
        (out / deckctl.BUILD_MANIFEST).unlink(missing_ok=True)
        self.assertEqual(deckctl.keep_hand_edits(out), [])
        deckctl.record_outputs(out, [out / 'presentation.pptx'])
        (out / 'presentation_live_reveal.pptx').write_bytes(b'not rebuilt')
        deckctl.record_outputs(out, [out / 'presentation_live_reveal.pptx'])
        self.assertEqual(set(deckctl.recorded_outputs(out)), {'presentation.pptx', 'presentation_live_reveal.pptx'})

    def test_word_wider_than_box_warns(self):
        # D-062 R2: PowerPoint breaks a word wider than its box mid-word; the fix is a wider box, never smaller type
        import pptx_qa
        from pptx import Presentation
        from pptx.util import Inches, Pt
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        for name, width in (('pai:step', 1.2), ('pai:callout', 6.0)):
            box = slide.shapes.add_textbox(Inches(0.5), Inches(1), Inches(width), Inches(1))
            box.name = name
            box.text_frame.word_wrap = True
            run = box.text_frame.paragraphs[0].add_run()
            run.text, run.font.size = 'Internationalisation plan', Pt(18)
        deck = self.work / 'fit.pptx'
        prs.save(deck)
        warns = pptx_qa.word_fit_warnings(deck)
        self.assertEqual(len(warns), 1)
        self.assertIn("'pai:step'", warns[0])
        self.assertIn('Internationalisation', warns[0])

    def spec_warnings(self, edit):
        path = self.fixture()
        spec = yaml.safe_load(path.read_text(encoding='utf-8'))
        edit(spec)
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']

    def test_formula_drama_title_warns(self):
        # D-062 R3: reframe formulas warn; plain negation and additive "không chỉ … mà còn" do not
        def set_title(text):
            return lambda spec: spec['slides'][0]['word_jobs']['takeaway_title'].update(text=text)
        drama = [w for w in self.spec_warnings(set_title("It’s not a price problem, it’s a timing problem.")) if 'ANTI-TTL-003' in w]
        self.assertEqual(len(drama), 1)
        for plain in ("Price is not enough to explain the drop in evening sales.", "Doanh thu không chỉ tăng mà còn ổn định suốt quý bốn."):
            self.assertFalse(any('ANTI-TTL-003' in w for w in self.spec_warnings(set_title(plain))), plain)
        self.assertTrue(validate_spec.FORMULA_DRAMA_RE.search('Không phải thiếu người mà là xếp ca sai giờ'))

    def test_straight_quotes_warn_once_per_slide(self):
        # D-062 R4: straight quotes in audience text or notes warn, one line per slide; abbreviated years are exempt
        def edit(spec):
            wj = spec['slides'][0]['word_jobs']
            wj['chart_title'] = "Sales by café's region, '24"
            wj['source_footnote'] = 'Source: "Menu review" survey.'
        quotes = [w for w in self.spec_warnings(edit) if 'straight quotes' in w]
        self.assertEqual(len(quotes), 1)
        self.assertIn('2 string(s)', quotes[0])
        self.assertIsNone(validate_spec.STRAIGHT_QUOTE_RE.search("Revenue in ’24 and '25, a 6'2\" screen"))
        self.assertFalse(any('straight quotes' in w for w in self.spec_warnings(lambda spec: None)))

    def test_build_rejects_bad_source_before_renderer(self):
        path = self.fixture()
        spec = yaml.safe_load(path.read_text(encoding='utf-8'))
        spec['slides'][0]['visual_spec']['panels'][0]['series'][0]['data_points'][0]['source_cell_ref'] = 'missing.csv!R2C2'
        path.write_text(yaml.safe_dump(spec), encoding='utf-8')
        with patch('pptx_renderer.compile_pptx') as compile_mock:
            self.assertEqual(deckctl.cmd_build(self.work, False, skip_qa=True), 1)
            compile_mock.assert_not_called()

    def test_missing_inputs_is_build_error(self):
        self.fixture()
        with patch.object(Path, 'is_dir', return_value=False):
            errors = deckctl.prebuild_errors(self.work)
        self.assertTrue(any('Missing inputs/' in e for e in errors))

    def test_unapproved_and_edited_upstream_rejected(self):
        self.fixture()
        path = self.work / 'artifacts/storyline.md'
        text = path.read_text(encoding='utf-8')
        path.write_text(text.replace('checkpoint_g3_status: approved', 'checkpoint_g3_status: pending'), encoding='utf-8')
        self.assertTrue(any('must be approved' in e for e in deckctl.prebuild_errors(self.work)))
        path.write_text(text + '\nChanged after approval.\n', encoding='utf-8')
        self.assertTrue(any('hash mismatch' in e for e in deckctl.prebuild_errors(self.work)))

    def test_valid_pre_g4_build_is_allowed(self):
        path = self.fixture()
        spec = yaml.safe_load(path.read_text(encoding='utf-8'))
        spec['g4_review_audit']['status'] = 'pending'
        path.write_text(yaml.safe_dump(spec), encoding='utf-8')
        self.assertEqual(deckctl.prebuild_errors(self.work), [])

    def test_smoke_keep_never_removes_existing_files(self):
        sentinel = self.work / 'keep.txt'
        sentinel.write_text('user data', encoding='utf-8')
        self.assertEqual(deckctl.cmd_smoke(self.work), 2)
        self.assertEqual(sentinel.read_text(encoding='utf-8'), 'user data')

    def test_stale_qa_stops_before_render(self):
        path = self.fixture()
        spec = yaml.safe_load(path.read_text(encoding='utf-8'))
        spec['deck_meta']['deck_title'] = 'Edited after rendering'
        path.write_text(yaml.safe_dump(spec), encoding='utf-8')
        with patch('render_qa_pngs.render_qa_pngs') as render:
            self.assertEqual(deckctl.cmd_qa(self.work), 2)
            render.assert_not_called()

    def test_current_qa_can_render(self):
        self.fixture()
        manifest = self.work / 'renders/render_manifest.json'
        manifest.write_text('{"render_source": "pptx_powerpoint"}', encoding='utf-8')
        with patch('render_qa_pngs.render_qa_pngs', return_value=manifest) as render:
            self.assertEqual(deckctl.cmd_qa(self.work), 0)
            render.assert_called_once()

    def test_no_renderer_still_builds_with_labelled_previews(self):
        # D-044: without PowerPoint or LibreOffice the deck stands and renders/ holds previews that are not G4 evidence
        import render_qa_pngs
        self.fixture()
        with patch.dict('os.environ', {'DATA_STORY_SLIDE_DECK_RENDERER': 'none'}):
            self.assertEqual(render_qa_pngs.choose_renderers(), [])
            self.assertEqual(deckctl.cmd_qa(self.work), 0)
        manifest = yaml.safe_load((self.work / 'renders/render_manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['render_source'], 'pillow_preview')
        spec = yaml.safe_load((self.work / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        warns = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']
        self.assertTrue(any('D-044' in w and 'presentation.pptx' in w for w in warns))

    def test_renderer_order_and_forced_choice(self):
        import render_qa_pngs
        with patch.object(render_qa_pngs, 'find_powerpoint', return_value=True), patch.object(render_qa_pngs, 'find_soffice', return_value='soffice'):
            self.assertEqual([n for n, _ in render_qa_pngs.choose_renderers('auto')], ['powerpoint', 'libreoffice'])
            self.assertEqual([n for n, _ in render_qa_pngs.choose_renderers('libreoffice')], ['libreoffice'])
        with patch.object(render_qa_pngs, 'find_powerpoint', return_value=False), patch.object(render_qa_pngs, 'find_soffice', return_value=None):
            with self.assertRaises(render_qa_pngs.RendererUnavailable):
                render_qa_pngs.render_qa_pngs(self.work / 'x.pptx', self.work / 'r', renderer='auto')

    def test_claude_failure_is_propagated(self):
        with patch.object(installer.shutil, 'which', return_value='fake-claude'), patch.object(installer.subprocess, 'call', return_value=7):
            with self.assertRaises(SystemExit):
                installer.claude_code('user', False, False)

    def test_missing_claude_is_not_success(self):
        with patch.object(installer.shutil, 'which', return_value=None):
            with self.assertRaises(SystemExit):
                installer.claude_code('user', False, False)

    def test_install_uninstall_preserves_unmanaged_skills(self):
        skills = self.work / 'skills'
        unmanaged = skills / 'deck-builder'
        unmanaged.mkdir(parents=True)
        (unmanaged / 'keep.txt').write_text('user data', encoding='utf-8')
        installer.install_skill_copies(ROOT / '40_plugin', skills, False, False)
        self.assertEqual(len(list(skills.glob('*/.data-story-slide-deck-managed'))), 6)
        installer.remove_skill_copies(skills, False)
        self.assertTrue((unmanaged / 'keep.txt').exists())
        self.assertEqual(len(list(skills.glob('*/.data-story-slide-deck-managed'))), 0)

    def bars(self, family, values, lo=-100, hi=0):
        panel = {'chart_family': family, 'x_axis': {'categories': ['A']}, 'y_axis': {'min': lo, 'max': hi},
                 'series': [{'color_hex': '#D95F02', 'data_points': [{'category': 'A', 'value': v}]} for v in values]}
        svg = html_renderer.render_svg_chart_panel(panel, {}, {})
        return [{k: float(el.attrib[k]) for k in ('x','y','width','height')}
                for el in ET.fromstring(svg).iter() if el.tag.endswith('rect') and el.get('fill') == '#D95F02']

    def test_negative_vertical_bar_uses_zero_endpoint(self):
        full = self.bars('vertical_bar_chart', [-100], -200)[0]
        half = self.bars('vertical_bar_chart', [-50], -200)[0]
        zero = self.bars('vertical_bar_chart', [0], -200)[0]
        self.assertAlmostEqual(full['height'], 2 * half['height'], delta=.2)
        self.assertEqual(zero['height'], 0)

    def test_negative_horizontal_bar_uses_zero_endpoint(self):
        full = self.bars('horizontal_bar_chart', [-100], -200)[0]
        half = self.bars('horizontal_bar_chart', [-50], -200)[0]
        zero = self.bars('horizontal_bar_chart', [0], -200)[0]
        self.assertAlmostEqual(full['width'], 2 * half['width'], delta=.2)
        self.assertEqual(zero['width'], 0)

    def test_mixed_stack_separates_signs(self):
        positive, negative = self.bars('stacked_bar_chart', [50, -50], -100, 100)
        self.assertAlmostEqual(positive['height'], negative['height'], delta=.2)
        self.assertAlmostEqual(positive['y'] + positive['height'], negative['y'], delta=.2)

class EditorialRegressions(unittest.TestCase):
    """D-035: title weight, reading notes, implication callouts and resistance mapping."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def deck(self):
        from pptx import Presentation
        return Presentation(str(self.RUN / 'output/presentation.pptx'))

    def test_title_spans_keep_title_weight(self):
        for slide in content_slides(self.deck()):
            title = next(sh for sh in slide.shapes if sh.name == 'pai:takeaway_title')
            weights = {r.font.bold for p in title.text_frame.paragraphs for r in p.runs if r.text.strip()}
            self.assertEqual(weights, {True})

    def test_html_span_inherits_weight(self):
        html = html_renderer.apply_color_tie_html('Costs rose fast', [{'substring': 'rose', 'color_hex': '#123456'}])
        self.assertIn('font-weight:inherit', html)
        html = html_renderer.apply_color_tie_html('Costs rose fast', [{'substring': 'rose', 'color_hex': '#123456', 'bold': False}])
        self.assertIn('font-weight:400', html)

    def test_reading_note_sits_quietly_above_source(self):
        for slide in content_slides(self.deck()):
            shapes = {sh.name: sh for sh in slide.shapes}
            note = shapes.get('pai:reading_note')
            if note is None:
                continue
            source = shapes['pai:source_footnote']
            self.assertTrue(note.text_frame.text.startswith('Lưu ý: '))
            self.assertLessEqual(note.top + note.height, source.top)
            self.assertEqual(note.text_frame.paragraphs[0].font.size, source.text_frame.paragraphs[0].font.size)
            self.assertIn(note.fill.type, (None, MSO_FILL.BACKGROUND))  # unfilled text box
            for sh in slide.shapes:
                if sh.has_chart or sh.name in ('pai:callout', 'pai:annotation'):
                    self.assertLessEqual(sh.top + sh.height, note.top, sh.name)

    def test_implication_callout_is_neutral(self):
        slide = content_slides(self.deck())[1]
        card = next(sh for sh in slide.shapes if sh.name == 'pai:callout')
        self.assertEqual(card.text_frame.paragraphs[0].text, 'Ý nghĩa')
        self.assertEqual(str(card.fill.fore_color.rgb), 'F3F4F6')  # annotation grey, not the accent tint

    def test_html_statement_hero_uses_implication_label(self):
        text = (self.RUN / 'output/presentation.html').read_text(encoding='utf-8')
        self.assertNotIn('Quyết định cần phê duyệt hôm nay', text)
        for css in ('1px solid #D1D5DB', '1.5px solid var(--accent)', '2px solid var(--accent)'):
            self.assertNotIn(css, text)  # cards: fill only, no outline (ANTI-DSN-002)

    def test_html_type_follows_delivery_mode_and_notes_start_hidden(self):
        """B-8: slide-relative type at the PRIN-DSN-005 scale; presenter notes are not shown to the audience by default."""
        import re
        text = (self.RUN / 'output/presentation.html').read_text(encoding='utf-8')
        self.assertIn('container-type: inline-size', text)
        self.assertIn('font-size: calc(var(--pt) * 24);', text)       # hybrid deck: projected title size
        self.assertIn('id="speaker-notes" hidden', text)
        chart_pts = [float(v) for v in re.findall(r'data-pt="([0-9.]+)"', text)]
        self.assertTrue(chart_pts)
        self.assertGreaterEqual(min(chart_pts), 12.0)                  # label floor for projected decks
        self.assertNotIn('[:18]', (ROOT / '40_plugin/scripts/html_renderer.py').read_text(encoding='utf-8'))

    def test_note_like_callout_warns(self):
        spec = yaml.safe_load((self.RUN / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        spec['slides'][1]['word_jobs']['recommendation_callout']['text'] = 'Lưu ý: các tỷ lệ không cộng thành 100%.'
        res = validate_spec.validate_slide_spec_dict(spec, 'mutated')
        self.assertTrue(any('reads as a reading note' in w for w in res['warnings']))

    def test_resistance_assessment_needs_reason(self):
        text = (self.RUN / 'artifacts/context_brief.md').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'context_brief.md'
            p.write_text(text, encoding='utf-8')
            self.assertFalse([e for e in validate_spec.validate_context_brief(p)['errors'] if 'G1.2' in e])
            p.write_text(text.replace('resistance_reason:', 'old_reason:'), encoding='utf-8')
            self.assertTrue([e for e in validate_spec.validate_context_brief(p)['errors'] if 'resistance_reason' in e])

class MilestoneARegressions(unittest.TestCase):
    """P7-A4 pilot findings: percentage-point axes, first-render cycle, statement layout."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def test_percent_points_format_quotes_once(self):
        import pptx_renderer
        self.assertEqual(pptx_renderer.percent_points_format('0%', 60), '0"%"')
        self.assertEqual(pptx_renderer.percent_points_format('0"%"', 60), '0"%"')  # pilot case: was 0""%"" -> 100x labels
        self.assertEqual(pptx_renderer.percent_points_format('0%', 1.0), '0%')    # true fractions keep Excel's percent

    def spec(self):
        return yaml.safe_load((self.RUN / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))

    def unrendered(self, spec):
        for s in spec['slides']:
            q = s['claim_evidence_contract']['rendered_png_qa']
            q['zero_text_overlap_or_clipping'] = q['compound_word_linebreak_safe'] = False
        return spec

    def test_first_render_allows_uninspected_flags(self):
        spec = self.unrendered(self.spec())
        spec['g4_review_audit']['status'] = 'pending'
        res = validate_spec.validate_slide_spec_dict(spec, 'pre-render', self.RUN)
        self.assertEqual(res['errors'], [])

    def test_completed_review_requires_inspected_flags(self):
        spec = self.unrendered(self.spec())
        res = validate_spec.validate_slide_spec_dict(spec, 'reviewed', self.RUN)
        self.assertTrue(any('render inspection flags' in e for e in res['errors']))

    def test_statement_content_does_not_hug_the_top(self):
        from pptx import Presentation

        def gaps(run):
            slide = next(sl for sl in Presentation(str(ROOT / '50_evals/runs' / run / 'output/presentation.pptx')).slides
                         if any(sh.name == 'pai:statement_hero' for sh in sl.shapes))  # the closing slide, before the appendix
            hero = next(sh for sh in slide.shapes if sh.name == 'pai:statement_hero')
            steps = [sh for sh in slide.shapes if sh.name == 'pai:step']
            return hero.top / 914400 - 1.4, 6.75 - max(sh.top + sh.height for sh in steps) / 914400

        top_gap, bottom_gap = gaps('bench_vi_bep_giao_do_an')  # short step cards: the block sits one third down
        self.assertGreater(top_gap, 0.2)
        self.assertGreater(bottom_gap, top_gap)  # more air below than above
        top_gap, bottom_gap = gaps('bench_vi_briefing_no_ask')  # D-064 tiles fill the body: clear of the header and the source
        self.assertGreater(top_gap, 0.2)
        self.assertGreater(bottom_gap, 0.2)

    def test_powerpoint_reads_label_format_and_size(self):
        """PowerPoint ignores paragraph-level label formatting and wraps labels at its own width (P7-B1 finding)."""
        import zipfile
        c = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
        a = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
        deck = ROOT / '50_evals/runs/bench_en_nurse_staffing/output/presentation.pptx'
        with zipfile.ZipFile(deck) as z:
            charts = [ET.fromstring(z.read(n)) for n in z.namelist() if n.startswith('ppt/charts/chart')]
            slides = [z.read(n).decode('utf-8') for n in z.namelist() if n.startswith('ppt/slides/slide')]
        labels = [d for ch in charts for d in ch.iter(c + 'dLbl') if list(d.iter(a + 't'))]
        self.assertTrue(labels)
        for d in labels:
            for r in d.iter(a + 'r'):
                self.assertIsNotNone(r.find(f'{a}rPr/{a}solidFill'))
            self.assertIn('CE6537A1-D6FC-4f65-9D91-7224C49458BB', ET.tostring(d, encoding='unicode'))
        self.assertFalse(any('<p:cxnSp' in s and '<p:style>' in s.split('<p:cxnSp', 1)[1].split('</p:cxnSp>', 1)[0] for s in slides))

class CoffeeWorkspace:
    """A temporary copy of the coffee benchmark with brief and spec helpers (D-040, D-043 tests)."""
    RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_d040_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name) / 'ws'
        shutil.copytree(self.RUN, self.work)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def spec(self):
        return yaml.safe_load((self.work / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))

    def set_brief(self, **fields):
        path = self.work / 'artifacts/context_brief.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm.update(fields)
        fm['status'] = 'draft'
        fm.pop('approvals', None)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')

    def stars_table(self):
        (self.work / 'inputs/model.csv').write_text('term,m1\nrenter,"0.06"\nincome_q1,"1.022***"\nowner,"-0.36**"\n', encoding='utf-8')

class AntigravityRemediation(CoffeeWorkspace, unittest.TestCase):
    """D-040: fixes P1–P8 from the Antigravity test on ANU Poll 58."""

    def test_p1_negative_bars_keep_their_colour_in_powerpoint(self):
        import pptx_qa
        from pptx_renderer import compile_pptx
        out = compile_pptx(self.spec(), self.work / 'out.pptx')
        from pptx import Presentation
        charts = [sh.chart._chartSpace for s in Presentation(str(out)).slides for sh in s.shapes if getattr(sh, 'has_chart', False)]
        self.assertTrue(any(ch.findall('.//c:barChart', pptx_qa.NS) for ch in charts))
        self.assertEqual(sum(pptx_qa.inverted_negative_bars(ch) for ch in charts), 0)
        self.assertGreater(pptx_qa.inverted_negative_bars(ET.fromstring(
            '<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:barChart><c:ser><c:idx val="0"/>'
            '<c:val><c:numRef><c:numCache><c:pt idx="0"><c:v>-0.4</c:v></c:pt></c:numCache></c:numRef></c:val></c:ser></c:barChart></c:chartSpace>')), 0)

    def test_p2_g2_stamp_survives_the_g3_section(self):
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm['checkpoint_g3_status'] = 'pending'
        fm.pop('approvals', None)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        validate_spec.stamp_approval(path, 'G2', 'Owner')
        text = path.read_text(encoding='utf-8')
        path.write_text(text.replace('## 6. `CHK-REV-001`', 'Extra G3 row written after G2.\n\n## 6. `CHK-REV-001`'), encoding='utf-8')
        self.assertFalse([e for e in validate_spec.validate_storyline(path)['errors'] if 'hash mismatch' in e])
        path.write_text(path.read_text(encoding='utf-8').replace('## 1. Analyst-Process', 'Edited G2 text.\n\n## 1. Analyst-Process'), encoding='utf-8')
        self.assertTrue([e for e in validate_spec.validate_storyline(path)['errors'] if 'hash mismatch' in e])

    def test_p2_inputs_prefix_and_missing_source_input(self):
        resolver = validate_spec.SourceResolver(self.work / 'inputs')
        self.assertEqual(resolver.check('inputs/menu_yoy.csv!R2C3', 15, '', None)[0], 'ok')
        self.set_brief(source_inputs=[{'path': 'inputs/missing.csv', 'type': 'dataset', 'verified': True}])
        res = validate_spec.validate_context_brief(self.work / 'artifacts/context_brief.md')
        self.assertTrue(any('missing.csv' in e for e in res['errors']))

    def test_p2_g4_10_pending_only_while_review_pending(self):
        spec = self.spec()
        spec['g4_review_audit']['checklist_results']['G4_10_rendered_png_geometry_inspection'] = 'pending'
        spec['g4_review_audit']['status'] = 'pending'
        self.assertFalse([e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors'] if 'G4_10' in e or 'G4.10' in e])
        spec['g4_review_audit']['status'] = 'agent_review_complete'
        self.assertTrue([e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors'] if 'G4_10' in e])

    def test_p3_unknown_key_is_named(self):
        spec = self.spec()
        spec['slides'][0]['word_jobs']['callout_box'] = {'box_text': 'x'}
        warns = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']
        self.assertTrue(any('callout_box' in w and 'annotations' in w for w in warns))

    def test_p4_dot_whisker_with_traced_intervals(self):
        from pptx_renderer import compile_pptx
        spec = self.spec()
        panel = next(p for s in spec['slides'] for p in (s.get('visual_spec') or {}).get('panels', []) if p['chart_family'] == 'horizontal_bar_chart')
        panel.update(chart_family='dot_whisker_chart', metric_kind='model_estimate')
        lo, hi = panel['y_axis']['min'], panel['y_axis']['max']
        for dp in panel['series'][0]['data_points']:
            dp['ci_low'], dp['ci_high'] = max(dp['value'] - 1, lo), min(dp['value'] + 1, hi)
        errs = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors']
        self.assertFalse([e for e in errs if 'interval' in e or 'dot_whisker' in e], errs)
        out = compile_pptx(spec, self.work / 'dw.pptx')
        import zipfile
        with zipfile.ZipFile(out) as z:
            self.assertTrue(any(b'<c:errBars>' in z.read(n) for n in z.namelist() if n.startswith('ppt/charts/')))
        self.assertIn('ci-whisker', html_renderer.render_svg_chart_panel(panel, {}, {}))
        panel['series'][0]['data_points'][0]['ci_low'] = panel['series'][0]['data_points'][0]['value'] + 0.5
        self.assertTrue(any('does not contain' in e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors']))
        for dp in panel['series'][0]['data_points']:
            dp.pop('ci_low'); dp.pop('ci_high')
        self.assertTrue(any('dot_whisker_chart' in e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors']))

    def test_p5_causal_wording_warns_for_observational_designs(self):
        spec = self.spec()
        spec['slides'][0]['word_jobs']['takeaway_title']['text'] = 'Staff shortages drive the sales decline this year.'
        spec['slides'][0]['word_jobs']['takeaway_title']['color_tie_spans'] = []
        self.assertFalse([w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'causal' in w])
        self.set_brief(study_design='observational_cross_section', analysed_population='Cafe staff, 2025')
        warns = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']
        self.assertTrue(any("causal wording 'drive'" in w for w in warns))
        self.assertTrue(any('record `population`' in w for w in warns))

    def test_p5_a_denied_cause_is_not_causal_wording(self):
        """Run 4: 'associations, not causes' was flagged as causal wording at G2."""
        for text, lang, want in (
            ('The survey and logit models support associations, not causes', 'en', None),
            ('Associations rather than causes', 'en', None),
            ('Income does not drive stress', 'en', None),
            ("Renting doesn't lead to stress once income is held", 'en', None),
            ('Income drives stress', 'en', 'drives'),
            ('Not only income drives stress', 'en', 'drives'),
            ('Costs rose, not because of the price but due to volume', 'en', 'due to'),
            ('Thu nhập không gây ra căng thẳng', 'vi', None),
            ('Đây là liên hệ, chứ không phải là nguyên nhân', 'vi', None),
            ('Thu nhập gây ra căng thẳng', 'vi', 'gây ra'),
        ):
            self.assertEqual(validate_spec.causal_wording(text, lang), want, text)

    def test_p6_evidence_ledger_checks_null_results_and_stars(self):
        self.stars_table()
        self.set_brief(study_design='observational_cross_section', analysed_population='Adults')
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm['checkpoint_g2_status'] = fm['checkpoint_g3_status'] = 'pending'
        fm.pop('approvals', None)
        fm['evidence_ledger'] = [
            {'question': 'RQ1', 'variable': 'renter', 'direction': 'none', 'significance': 'not_significant', 'source_cell_ref': 'model.csv!R2C2'},
            {'question': 'RQ1', 'variable': 'income', 'direction': 'negative', 'significance': 'significant', 'source_cell_ref': 'model.csv!R3C2', 'reported_on': [1]},
            {'question': 'RQ2', 'variable': 'owner', 'direction': 'negative', 'significance': 'significant', 'source_cell_ref': 'model.csv!R4C2', 'reported_on': [2]},
        ]
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        errs = validate_spec.validate_storyline(path)['errors']
        self.assertTrue(any("'renter'" in e and 'null result' in e for e in errs))
        self.assertTrue(any("'income'" in e and 'direction' in e for e in errs))
        self.assertFalse(any("'owner'" in e for e in errs))

    def test_p7_shared_understanding_needs_no_ask(self):
        self.set_brief(action_contract={'objective': 'shared_understanding'})
        errs = validate_spec.validate_context_brief(self.work / 'artifacts/context_brief.md')['errors']
        self.assertFalse([e for e in errs if 'G1.3' in e])
        self.set_brief(action_contract={'objective': 'decision'})
        errs = validate_spec.validate_context_brief(self.work / 'artifacts/context_brief.md')['errors']
        self.assertTrue([e for e in errs if 'primary_action' in e])


class Run2Remediation(CoffeeWorkspace, unittest.TestCase):
    """D-043: fixes Q1–Q5 from the second ANU Poll 58 run."""

    def warns(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']

    def set_storyline(self, **fields):
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm.update(fields)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')

    def estimate_panel(self, spec):
        panel = spec['slides'][1]['visual_spec']['panels'][0]
        panel['metric_kind'] = 'model_estimate'
        return panel

    def test_q1_stated_quantities_parse_shares_not_ordinals(self):
        q = validate_spec.stated_quantities
        self.assertEqual([v for _, v, _ in q('Stress affects two-fifths of renters.', 'en')], [40.0])
        self.assertEqual([v for _, v, _ in q('Nearly three in ten mortgagors fell behind.', 'en')], [30.0])
        self.assertEqual(q('Sales rose for a third consecutive year in the first half of 2024.', 'en'), [])
        self.assertEqual(q('Renter estimate, 95% CI [-0.35, 0.33].', 'en'), [])
        self.assertEqual([v for _, v, _ in q('Gần một phần ba hộ gặp khó khăn.', 'vi')], [100 / 3])
        self.assertIsNotNone(validate_spec.quantity_mismatch('two-fifths', 40.0, 'share', [71.4, 28.6], []))
        self.assertIsNone(validate_spec.quantity_mismatch('three in ten', 30.0, 'share', [71.4, 28.6], []))

    def test_q1_title_quantity_warns_against_the_chart(self):
        spec = self.spec()
        spec['slides'][1]['word_jobs']['annotations'][0]['text'] = 'Mint Chill lost two-fifths of its sales.'
        spec['slides'][1]['word_jobs']['annotations'][0]['color_tie_spans'] = []
        self.assertTrue(any("'two-fifths of'" in w and 'slide_02' in w for w in self.warns(spec)))
        self.assertFalse([w for w in self.warns(self.spec()) if 'D-043' in w and 'states about' in w])
        self.set_brief(study_design='descriptive', analysed_population='Cafe customers, 2025')
        spec = self.spec()
        spec['slides'][1]['word_jobs']['takeaway_title']['text'] = 'Mint Chill sales fell 18% while Hazelnut Cloud fell 14%.'
        spec['slides'][1]['word_jobs']['takeaway_title']['color_tie_spans'] = []
        spec['g4_review_audit']['status'] = 'agent_review_complete'
        spec['g4_review_audit']['source_reread'] = [{'slide_number': 2, 'title_claim': 'x', 'source_checked': 'menu_yoy.csv', 'sign_ok': True, 'significance_ok': True, 'population_ok': True}]
        self.assertTrue(any('title_quantity' in w for w in self.warns(spec)))
        spec['g4_review_audit']['source_reread'][0]['title_quantity'] = '18% vs -18 plotted: pass'
        self.assertFalse(any('title_quantity' in w for w in self.warns(spec)))

    def test_q2_ledger_covers_plotted_estimates_and_appendix_is_kept(self):
        spec = self.spec()
        self.estimate_panel(spec)
        self.set_storyline(evidence_ledger=[{'question': 'RQ1', 'variable': 'Espresso Tonic', 'direction': 'positive', 'significance': 'not_tested', 'source_cell_ref': 'menu_yoy.csv!R2C3', 'reported_on': [2]}])
        warns = [w for w in self.warns(spec) if 'evidence_ledger' in w and 'slide_02' in w]
        self.assertTrue(warns and 'Iced Matcha' in warns[0] and 'Espresso Tonic' not in warns[0])
        self.set_storyline(pruned_analyst_artifacts=[{'item': 'Cost sheet', 'disposition': 'moved_to_appendix', 'reason': 'r', 'audience_need': 'n'}])
        no_appendix = self.spec()
        no_appendix.pop('appendix_slides', None)  # the coffee benchmark carries an appendix table (D-055)
        self.assertTrue(any('appendix' in w and 'Cost sheet' in w for w in self.warns(no_appendix)))

    def test_q3_intervals_in_source_and_mixed_units(self):
        (self.work / 'inputs/est.csv').write_text('term,coef,ci_low,ci_high\nrenter,0.62,0.32,0.93\ntrust_std,0.28,0.15,0.41\n', encoding='utf-8')
        (self.work / 'inputs/tab.csv').write_text('term,m1\nrenter,"0.625***"\n,"(0.155)"\n', encoding='utf-8')
        r = validate_spec.SourceResolver(self.work / 'inputs')
        self.assertIn('ci_low', validate_spec.source_interval_hint(r, 'est.csv!R2C2'))
        self.assertIn('standard errors', validate_spec.source_interval_hint(r, 'tab.csv!R2C2'))
        self.assertIsNone(validate_spec.source_interval_hint(r, 'menu_yoy.csv!R2C3'))
        panel = {'panel_id': 'p', 'chart_family': 'horizontal_bar_chart', 'metric_kind': 'model_estimate', 'uncertainty_omitted_reason': 'Bars show magnitudes.',
                 'series': [{'series_name': 's', 'data_points': [{'category': 'Renter', 'value': 0.62, 'source_cell_ref': 'est.csv!R2C2'},
                                                                  {'category': 'Political trust', 'value': 0.28, 'source_cell_ref': 'est.csv!R3C2'}]}]}
        _, warns = validate_spec.research_panel_issues('s1', {'visual_spec': {'panels': [panel]}}, r, True)
        self.assertTrue(any('source holds the intervals' in w for w in warns))
        self.assertTrue(any('mixes units' in w for w in warns))
        panel['series'][0]['data_points'] = panel['series'][0]['data_points'][:1]
        _, warns = validate_spec.research_panel_issues('s1', {'visual_spec': {'panels': [panel]}}, r, True)
        self.assertFalse(any('mixes units' in w for w in warns))

    def test_q3_log_odds_while_margins_exist(self):
        spec = self.spec()
        self.estimate_panel(spec)
        spec['slides'][1]['word_jobs']['chart_title'] = 'Log-odds of a sales decline by drink'
        self.assertFalse(any('log-odds/logit' in w for w in self.warns(spec)))
        (self.work / 'inputs/RQ1_margins.csv').write_text('x\n1\n', encoding='utf-8')
        self.assertTrue(any('log-odds/logit' in w and 'RQ1_margins.csv' in w for w in self.warns(spec)))
        spec['slides'][1]['visual_spec']['panels'][0]['estimate_scale_reason'] = 'Assessors asked for coefficients.'
        self.assertFalse(any('log-odds/logit' in w for w in self.warns(spec)))

    def test_q4_effect_oppose_and_prescriptive_wording(self):
        self.set_brief(study_design='observational_cross_section', analysed_population='Cafe customers', action_contract={'objective': 'shared_understanding'})
        spec = self.spec()
        self.estimate_panel(spec)
        wj = spec['slides'][1]['word_jobs']
        spec['slides'][1]['visual_spec']['panels'][0]['panel_chart_title'] = 'Menu effect on sales'
        wj['annotations'][0].update(text='Mint Chill buyers oppose the change (-0.36).', color_tie_spans=[])
        wj['recommendation_callout'].update(text='The menu team must replace Mint Chill.', kind='implication', color_tie_spans=[])
        warns = self.warns(spec)
        self.assertTrue(any("'effect' reads as causal" in w for w in warns))
        self.assertTrue(any("'oppose'" in w for w in warns))
        self.assertTrue(any("prescriptive 'must'" in w for w in warns))
        spec['slides'][1]['visual_spec']['panels'][0]['panel_chart_title'] = 'Average marginal effects on sales'
        self.assertFalse(any("reads as causal" in w and 'panel_chart_title' in w for w in self.warns(spec)))
        self.assertFalse(validate_spec.PRESCRIPTIVE_RE['vi'].search('Vì chi phí tăng nên doanh thu giảm; nhãn nằm bên phải.'))

    def test_q5_negative_bar_label_gets_room_and_dot_whisker_labels_all(self):
        from pptx_renderer import compile_pptx
        import zipfile
        spec = self.spec()
        out = compile_pptx(spec, self.work / 'b10.pptx')
        with zipfile.ZipFile(out) as z:
            mins = [float(m) for n in z.namelist() if n.startswith('ppt/charts/chart') for m in __import__('re').findall(r'<c:min val="([-\d.]+)"', z.read(n).decode('utf-8'))]
        self.assertTrue(any(m < -20 for m in mins), mins)  # slide 2: -18% bar on a [-20, 20] axis gets room for its label
        # HTML: the "-18%" label (anchored at its right end) starts inside the plot, clear of the category labels
        svg = html_renderer.render_svg_chart_panel(spec['slides'][1]['visual_spec']['panels'][0], spec['slides'][1], spec['deck_meta'])
        import re as _re
        cat_x = float(_re.search(r'<text x="([\d.]+)"[^>]*text-anchor="end"[^>]*>Mint Chill Cold Brew<', svg).group(1))
        lbl_x = float(_re.search(r'<text x="([\d.]+)"[^>]*text-anchor="end"[^>]*>-18%<', svg).group(1))
        self.assertGreater(lbl_x - 4 * 9, cat_x + 10)  # label width ~4 characters
        css = html_renderer.compile_html(spec, self.work / 'deck.html').read_text(encoding='utf-8')
        self.assertIn('.layout-two_sided_paired_views .panels-count-2 + .side-zone > div', css)
        panel = self.estimate_panel(spec)
        panel['chart_family'] = 'dot_whisker_chart'
        for dp in panel['series'][0]['data_points']:
            dp['ci_low'], dp['ci_high'] = dp['value'] - 1, dp['value'] + 1
        panel['series'][0]['direct_label_placement'] = 'right_endpoint'
        self.assertTrue(any('bar_end' in w and 'dot-whisker' in w for w in self.warns(spec)))


def estimate_slide(s_id, title, panels, note='', population='adults'):
    return {'slide_id': s_id, 'word_jobs': {'takeaway_title': {'text': title}, 'reading_note': note},
            'claim_evidence_contract': {'population': population}, 'visual_spec': {'panels': panels}}


def estimate_panel(p_id, title, points, family='horizontal_bar_chart', role='context_greyscale', **extra):
    return dict({'panel_id': p_id, 'panel_chart_title': title, 'chart_family': family, 'metric_kind': 'model_estimate',
                 'series': [{'series_name': 'Estimate', 'visual_role': role, 'data_points': points}]}, **extra)


class Run3Remediation(CoffeeWorkspace, unittest.TestCase):
    """D-046: fixes Z1–Z6 from the third ANU Poll 58 run."""

    def scope(self, slides):
        return validate_spec.claim_scope_issues(slides, None, 'en')

    def test_z4_frontmatter_ends_only_on_a_whole_line(self):
        path = self.work / 'artifacts/fm.md'
        path.write_text('---\na: 1\n# --- RQ1 ---\nb: 2\n---\nbody --- text\n', encoding='utf-8')
        fm, body, errs = validate_spec.parse_markdown_frontmatter(path)
        self.assertEqual((fm, errs), ({'a': 1, 'b': 2}, []))
        self.assertIn('body --- text', body)
        old = '---\nx: 1\n---\nbody\n'
        self.assertEqual(validate_spec.split_frontmatter(old), old.split('---', 2))

    def test_z1_absence_claim_over_borderline_estimate(self):
        point = {'category': 'Renter · Greens − Coalition · +12.5', 'value': 12.5, 'ci_low': -0.88, 'ci_high': 25.93}
        slide = estimate_slide('s9', 'Party divides only owners and mortgagors.', [estimate_panel('p', 'Party gap', [point])])
        self.assertTrue(any("'only' claims an absence" in w for w in self.scope([slide])))
        point.update(ci_low=-10.0)
        self.assertFalse(any('claims an absence' in w for w in self.scope([slide])))
        point.update(ci_low=-0.88)
        slide['word_jobs']['takeaway_title']['text'] = 'The renter gap is not significant at 5%.'
        self.assertFalse(any('claims an absence' in w for w in self.scope([slide])))
        (self.work / 'inputs/gaps.csv').write_text('contrast,diff,p\nG-C,12.5,0.067\nG-L,8.6,0.16\n', encoding='utf-8')
        r = validate_spec.SourceResolver(self.work / 'inputs')
        self.assertEqual(validate_spec.borderline_null({'source_cell_ref': 'gaps.csv!R2C2'}, r), 'p = 0.067')
        self.assertIsNone(validate_spec.borderline_null({'source_cell_ref': 'gaps.csv!R3C2'}, r))

    def test_z1_gap_contradicted_by_another_slides_levels(self):
        levels = [estimate_panel(f'p{party}', party, [{'category': f'Renter · {v}%', 'value': v}], family='vertical_bar_chart')
                  for party, v in (('Coalition', 48.4), ('Greens', 74.2))]
        other = [estimate_panel('q', 'Coalition', [{'category': 'Renter · 67.7%', 'value': 67.7}], family='vertical_bar_chart')]
        gap = {'category': 'Renter · Greens − Coalition · +12.5', 'value': 12.5}
        diff = estimate_slide('s9', 'Gaps', [estimate_panel('g', 'Party gap within each tenure', [gap])])
        slides = [estimate_slide('s7', 'Build', other, population='rq2a sample'), estimate_slide('s8', 'Levels', levels), diff]
        self.assertTrue(any('imply 25.8' in w and 's8' in w for w in self.scope(slides)))
        gap['value'] = 25.0
        self.assertFalse(any('imply' in w for w in self.scope(slides)))
        gap['value'] = 12.5
        diff['visual_spec']['panels'][0]['estimand'] = 'cell contrasts at average covariates'
        diff['word_jobs']['reading_note'] = 'Gaps are cell contrasts at average covariates, not the observed-group levels of slide 8.'
        self.assertFalse(any('imply' in w for w in self.scope(slides)))

    def test_z2_title_span_and_superlative(self):
        pts = [{'category': 'Renter Q1', 'value': 57.4, 'ci_low': 50.5, 'ci_high': 64.3}, {'category': 'Renter Q2', 'value': 55.1, 'ci_low': 48.0, 'ci_high': 62.0}]
        slide = estimate_slide('s5', 'Lowest-income renters face the highest risk.', [estimate_panel('p', 'Risk by profile', pts, role='focal_primary_tier1')])
        slide['word_jobs']['takeaway_title']['color_tie_spans'] = [{'substring': 'the poorest', 'linked_series_or_category': 'Income Q1 annotation'}]
        warns = self.scope([slide])
        self.assertTrue(any("'highest' ranks Renter Q1" in w for w in warns))
        self.assertTrue(any("'the poorest' is tied to 'Income Q1 annotation'" in w for w in warns))
        pts[1].update(ci_high=49.0)
        slide['word_jobs']['takeaway_title']['color_tie_spans'] = [{'substring': 'renters', 'linked_series_or_category': 'Renter bars'}]
        self.assertEqual(self.scope([slide]), [])

    def test_z3_unlabelled_bar_series_and_stacked_intervals(self):
        panel = estimate_panel('p', 'RQ1', [{'category': 'Renter', 'value': 0.1}])
        panel['series'].append({'series_name': 'Unweighted', 'visual_role': 'context_greyscale', 'data_points': [{'category': 'Renter', 'value': 0.2}]})
        slide = estimate_slide('s11', 'Signs hold.', [panel])
        self.assertTrue(any("tie ['Estimate', 'Unweighted']" in w for w in self.scope([slide])))
        slide['word_jobs']['takeaway_title']['color_tie_spans'] = [{'substring': 'a', 'linked_series_or_category': 'Estimate'}, {'substring': 'b', 'linked_series_or_category': 'Unweighted bars'}]
        self.assertFalse(any('no legend' in w for w in self.scope([slide])))
        stack = {'panel_id': 's', 'chart_family': 'stacked_bar_chart', 'series': [
            {'series_name': n, 'data_points': [{'category': 'All', 'value': v, 'ci_low': v - 2, 'ci_high': v + 2}]} for n, v in (('Stress', 28.6), ('No stress', 71.4))]}
        self.assertTrue(any('several stacked segments' in w for w in self.scope([estimate_slide('s2', 'x', [stack])])))

    def test_z3_renderer_threshold_colours_labels_and_axis_title(self):
        from pptx_renderer import compile_pptx, wrap_words_into_lines, RENDER_WARNINGS
        from pptx import Presentation
        spec = self.spec()
        panel = spec['slides'][1]['visual_spec']['panels'][0]
        panel['threshold_lines'] = [{'value': 0, 'label': 'No change'}]
        dps = panel['series'][0]['data_points']
        dps[0].pop('point_color_override_hex', None)
        dps[0]['point_visual_role_override'] = 'focal_primary_tier1'
        dps[1].update(ci_low=dps[1]['value'] - 3, ci_high=dps[1]['value'] + 3)
        panel['series'][0]['direct_label_placement'] = 'bar_end'
        prs = Presentation(compile_pptx(spec, self.work / 'z3.pptx'))
        shapes = list(content_slides(prs)[1].shapes)
        conn = [s for s in shapes if s.__class__.__name__ == 'Connector']
        self.assertTrue(any(c.begin_x == c.end_x and c.end_y > c.begin_y for c in conn))  # vertical threshold on horizontal bars
        chart = next(s for s in shapes if s.has_chart).chart
        accent = spec['deck_meta']['theme_palette']['two_tier_accent']['primary_focal_hex'].lstrip('#').upper()
        self.assertEqual(str(chart.plots[0].series[0].points[0].format.fill.fore_color.rgb), accent)
        dlbl = chart.plots[0].series[0].points[1].data_label._dLbl
        self.assertTrue(dlbl is not None and dlbl.xpath('./c:layout/c:manualLayout/c:x'))  # label moved past the whisker
        self.assertEqual(wrap_words_into_lines('Predicted Pr(support) (%)', 2), 'Predicted\nPr(support) (%)')
        RENDER_WARNINGS.clear()
        spec = self.spec()
        spec['slides'][1]['visual_spec']['panels'][0]['chart_family'] = 'vertical_bar_chart'
        with patch('pptx_renderer.fit_category_labels', lambda cats, *a: ([c if i % 2 == 0 else '' for i, c in enumerate(cats)], 1)):
            compile_pptx(spec, self.work / 'z3b.pptx')
        self.assertTrue(any('are hidden' in w for w in RENDER_WARNINGS))

    def test_z5_methods_audience_and_evaluative_verdicts(self):
        self.set_brief(study_design='observational_cross_section', analysed_population='Cafe customers',
                       action_contract={'objective': 'shared_understanding'})
        path = self.work / 'artifacts/storyline.md'
        self.assertFalse(any('D-046' in w for w in validate_spec.validate_storyline(path)['warnings']))
        self.set_brief(audience_assesses_method=True)
        self.assertTrue(any('G2.1 [D-046]' in w and 'limitations' in w for w in validate_spec.validate_storyline(path)['warnings']))
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm['methods_omitted_reason'] = 'Method was assessed in the written report.'
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        self.assertFalse(any('D-046' in w for w in validate_spec.validate_storyline(path)['warnings']))
        spec = self.spec()
        spec['slides'][1]['word_jobs']['takeaway_title'].update(text='Sales track the menu — the debate misdirects.', color_tie_spans=[])
        warns = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']
        self.assertTrue(any("'misdirects' judges" in w for w in warns))

    def test_html_bars_series_whiskers_axis_titles_and_labels(self):
        import re as _re
        spec = self.spec()
        slide = spec['slides'][1]
        panel = slide['visual_spec']['panels'][0]
        dps = panel['series'][0]['data_points']
        dps[0].update(ci_low=dps[0]['value'] - 3, ci_high=dps[0]['value'] + 3)
        panel['series'].append({'series_name': 'Last year', 'visual_role': 'context_greyscale', 'color_hex': '#9E9E9E',
                                'data_points': [dict(dp, value=dp['value'] / 2, formatted_label='LY') for dp in dps[:2]]})
        svg = html_renderer.render_svg_chart_panel(panel, slide, spec['deck_meta'])
        self.assertEqual(svg.count('>LY<'), 2)  # second series drawn
        self.assertIn('class="ci-whisker"', svg)
        line = {'chart_family': 'line_chart', 'x_axis': {'categories': ['A', 'B'], 'title': 'Year'}, 'y_axis': {'min': 0, 'max': 200, 'title': 'Staff'},
                'threshold_lines': [{'value': 100, 'label': 'Target staffing level'}],
                'series': [{'series_name': n, 'visual_role': 'context_greyscale', 'color_hex': '#9E9E9E', 'direct_label_placement': 'right_endpoint',
                            'data_points': [{'category': 'A', 'value': v}, {'category': 'B', 'value': v, 'formatted_label': f'{v} · {n}'}]}
                           for n, v in (('Managers', 138), ('Supervisors', 134))]}
        svg = html_renderer.render_svg_chart_panel(line, {}, {})
        self.assertIn('class="axis-title"', svg)
        ys = sorted(float(_re.search(r'y="([\d.]+)"', m.group(0)).group(1)) for m in _re.finditer(r'<text[^>]*>13[48] · \w+<', svg))
        self.assertGreater(ys[1] - ys[0], 12 * 1.15)  # endpoint labels no longer overlap
        self.assertIn("hashArgs.has('full')", html_renderer.compile_html(self.spec(), self.work / 'd.html').read_text(encoding='utf-8'))  # #slide=N&full

    def test_runtime_home_follows_installed_plugin_copy(self):
        home = Path(self.tmp.name) / 'custom_home'
        (home / 'venv').mkdir(parents=True)
        (home / 'plugin').mkdir()
        with patch.object(deckctl, 'PLUGIN_ROOT', home / 'plugin'), patch.dict('os.environ', {}, clear=False) as env:
            env.pop('DATA_STORY_SLIDE_DECK_HOME', None)
            self.assertEqual(deckctl.data_story_slide_deck_home(), home)

    def test_z6_zcode_target(self):
        home = Path(self.tmp.name) / 'home'
        self.assertEqual(installer.skill_dirs_for('zcode', 'user', None, home), [home / '.zcode' / 'skills'])
        self.assertEqual(installer.skill_dirs_for('zcode', 'project', home / 'p', home), [home / 'p' / '.agents' / 'skills'])
        self.assertIn('zcode', installer.TARGETS)


class ExplorableReviewRemediation(CoffeeWorkspace, unittest.TestCase):
    """D-048: X2 HTML counter and print view, X4 quantity check on notes."""

    def test_x2_counter_skips_appendix_and_print_view(self):
        import copy
        spec = self.spec()
        extra = copy.deepcopy(spec['slides'][0])
        extra['slide_id'] = 'appendix_01'
        spec['appendix_slides'] = [extra]
        page = html_renderer.compile_html(spec, self.work / 'd.html').read_text(encoding='utf-8')
        main = len(spec['slides'])
        # the HUD keeps the talk's count (D-048 X2); the footer prints the slide number (D-075)
        self.assertIn(f'data-counter="Slide 1 / {main}"', page)
        self.assertNotIn(f'/ {main + 1}"', page)
        self.assertIn('>Appendix 1<', page)
        self.assertIn('@media print', page)
        self.assertIn("addEventListener('beforeprint'", page)

    def test_x4_notes_and_reading_note_quantities(self):
        spec = self.spec()
        slide = spec['slides'][1]
        slide['word_jobs']['reading_note'] = 'Two-fifths of orders include it.'
        slide['progressive_reveal'] = {'enabled': True, 'reveal_steps': [{'step_number': 1, 'speaker_notes': 'About two-fifths of orders include it.'}]}
        warns = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']
        self.assertTrue(any('reading_note [G4.8 / G4.9 / D-043]' in w for w in warns))
        self.assertTrue(any('speaker_notes[0] [G4.8 / G4.9 / D-043]' in w for w in warns))
        # confidence levels and totals are not plotted shares (VCCI v2 pilot notes)
        self.assertEqual(validate_spec.stated_quantities('Khoảng tin cậy 95% không chồng lên nhau; không cộng thành 100%.', 'vi'), [])
        self.assertEqual(validate_spec.stated_quantities('A confidence level of 95%; shares do not add up to 100%.', 'en'), [])

    def test_x1_html_qa_reports_overflow(self):
        import html_qa
        with patch.dict('os.environ', {'DATA_STORY_SLIDE_DECK_BROWSER': str(self.work / 'none.exe')}),              patch.object(html_qa, 'BROWSER_CANDIDATES', []), patch.object(html_qa.shutil, 'which', return_value=None):
            with self.assertRaises(html_qa.BrowserUnavailable):
                html_qa.html_qa(self.work / 'd.html', self.work / 'qa')
        if not html_qa.find_browser():
            self.skipTest('no Edge, Chrome or Chromium on this computer')
        spec = self.spec()
        good = html_renderer.compile_html(spec, self.work / 'good.html')
        spec['slides'][1]['word_jobs']['annotations'] = [{'text': 'Mint Chill and Hazelnut Cloud lost the most sales in every region and quarter.'}] * 9
        bad = html_renderer.compile_html(spec, self.work / 'bad.html')
        report = html_qa.html_qa(good, self.work / 'qa_good')
        self.assertEqual(html_qa.findings(report), [])
        lead = 1 if pptx_renderer.has_title_slide(spec['deck_meta']) else 0  # D-075: the title slide is slide_00
        self.assertEqual(len(list((self.work / 'qa_good').glob('slide_*.png'))), lead + len(spec['slides']) + len(spec.get('appendix_slides') or []))
        issues = html_qa.findings(html_qa.html_qa(bad, self.work / 'qa_bad'))
        self.assertTrue(issues and all(i.startswith('HTML slide 02') for i in issues))

    def test_x1_html_qa_falls_back_on_empty_dom(self):
        """A browser that returns an empty DOM (headless Edge 158) is skipped for the next one."""
        import html_qa
        broken, working = self.work / 'broken.exe', self.work / 'working.exe'
        for exe in (broken, working):
            exe.write_bytes(b'')
        deck = self.work / 'deck.html'
        deck.write_text('<meta name="slide-spec-sha256" content="abc123">', encoding='utf-8')
        qa = {'errors': [], 'slides': [{'index': 1, 'id': 'title_slide', 'issues': []}, {'index': 2, 'id': 's1', 'issues': []}]}
        dom = '<script type="application/json" id="qa-report">' + json.dumps(qa) + '</script>'
        calls = []

        def fake_run(browser, url, extra, width, height, timeout_s=90, parent=None):
            calls.append((browser, extra[0]))
            if extra == ['--dump-dom']:
                return '' if browser == str(broken) else dom
            Path(extra[0].split('=', 1)[1]).write_bytes(b'png')
            return ''

        with patch.dict('os.environ', {'DATA_STORY_SLIDE_DECK_BROWSER': ''}),              patch.object(html_qa, 'BROWSER_CANDIDATES', [str(broken), str(working)]),              patch.object(html_qa.shutil, 'which', return_value=None),              patch.object(html_qa, 'run_headless', side_effect=fake_run):
            report = json.loads(html_qa.html_qa(deck, self.work / 'qa').read_text(encoding='utf-8'))
            self.assertEqual(report['browser'], str(working))
            self.assertEqual(report['browsers_skipped'], [f'{broken}: empty DOM'])
            self.assertEqual(sorted(p.name for p in (self.work / 'qa').glob('slide_*.png')), ['slide_00.png', 'slide_01.png'])
            self.assertTrue(all(b == str(working) for b, flag in calls if flag != '--dump-dom'))
            with patch.object(html_qa, 'BROWSER_CANDIDATES', [str(broken)]):
                with self.assertRaisesRegex(RuntimeError, 'every browser returned an empty DOM'):
                    html_qa.html_qa(deck, self.work / 'qa2')

class TitleClaimChecks(CoffeeWorkspace, unittest.TestCase):
    """PAT-TTL-002: title numbers shown on the slide, accent, count words, unit wording and title shapes (EN)."""

    def warns(self, spec):
        return [w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'PAT-TTL-002' in w]

    def title(self, spec, i, text, spans=None):
        spec['slides'][i]['word_jobs']['takeaway_title']['text'] = text
        spec['slides'][i]['word_jobs']['takeaway_title']['color_tie_spans'] = spans or []
        return spec

    def test_benchmark_titles_raise_nothing(self):
        self.assertEqual(self.warns(self.spec()), [])

    def test_title_number_in_inputs_but_not_on_the_slide(self):
        spec = self.title(self.spec(), 1, 'Mint Chill and Hazelnut Cloud fell while 398 baristas stayed.')
        hits = [w for w in self.warns(spec) if 'not on this slide' in w]
        self.assertTrue(hits and '398' in hits[0] and hits[0].startswith('slide_02.takeaway_title'))
        all_warns = validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']
        self.assertFalse([w for w in all_warns if 'D-049' in w and 'slide_02.takeaway_title' in w])  # in inputs/, so D-049 is quiet

    def test_accent_on_what_the_title_names(self):
        spec = self.title(self.spec(), 1, 'Mint Chill and Hazelnut Cloud fell the most among seasonal drinks.',
                          [{'substring': 'Mint Chill', 'color_hex': '#D95F02', 'linked_series_or_category': 'Espresso Tonic'}])
        self.assertTrue(any("tied to 'Espresso Tonic'" in w and 'context tier' in w for w in self.warns(spec)))
        spec = self.title(self.spec(), 1, 'Espresso Tonic and Mint Chill moved the most this year.')
        self.assertTrue(any('the title names Espresso Tonic' in w for w in self.warns(spec)))
        spec = self.title(self.spec(), 1, 'Mint Chill fell while Espresso Tonic grew the most this year.')
        self.assertFalse([w for w in self.warns(spec) if 'the title names' in w])  # set against the focal item

    def test_count_word_matches_the_chart(self):
        spec = self.title(self.spec(), 1, 'Three seasonal drinks fell the most this year.')
        self.assertTrue(any("'Three seasonal drinks' counts 3" in w for w in self.warns(spec)))
        spec = self.title(self.spec(), 1, 'Two seasonal drinks fell the most this year.')
        self.assertFalse([w for w in self.warns(spec) if 'counts' in w])
        self.assertEqual(validate_spec.count_word_hits('Hiring in two waves is the longest step over three years.', 'en'), [('two waves', 2)])

    def test_unit_wording_in_sentences(self):
        spec = self.spec()
        ann = spec['slides'][1]['word_jobs']['annotations'][0]
        ann['color_tie_spans'] = []
        for text, expect in (('Mint Chill fell 4pp more than Cocoa Crunch.', "'percentage points'"),
                             ('Espresso Tonic grew 2.5x faster than Flat White.', "'N times'"),
                             ('Mint Chill fell 4 points more than Cocoa Crunch.', 'after a percentage difference')):
            ann['text'] = text
            self.assertTrue(any(expect in w and 'annotations[0]' in w for w in self.warns(spec)), text)
        ann['text'] = 'Mint Chill fell 4 percentage points more than Cocoa Crunch.'
        self.assertFalse([w for w in self.warns(spec) if 'annotations[0]' in w])

    def test_title_shapes_across_the_deck(self):
        spec = self.spec()
        for i, t in enumerate(('Seasonal drinks fell, so the menu needs a refresh.',
                               'Two seasonal drinks fell the most, so replace them first.',
                               'Stores run 22 baristas short, so waits will grow.')):
            self.title(spec, i, t)
        self.assertTrue(any("slide_03.takeaway_title" in w and "three titles in a row use the ', so' shape" in w for w in self.warns(spec)))
        shapes = validate_spec.title_shape_warnings
        plain = [(f's{i}', 'Sales rose in every region.') for i in range(6)]
        self.assertEqual(shapes(plain[:5] + [('a', 'Sales: up'), ('b', 'Costs: down')] + plain[:1], 'en', 'G4.8'), [])
        self.assertTrue(any('3 of 8 titles' in w for w in shapes(plain[:5] + [('a', 'A: b'), ('b', 'C: d'), ('c', 'E: f')], 'en', 'G4.8')))
        self.assertFalse(shapes([('a', 'X, so y.'), ('b', 'Z, so w.')] + plain[:1] + [('c', 'Q, so r.')], 'en', 'G4.8'))


class TitleClaimChecksVi(TitleClaimChecks):
    """PAT-TTL-002 on the Vietnamese benchmark."""
    RUN = ROOT / '50_evals/runs/bench_vi_bep_giao_do_an'

    def test_title_number_in_inputs_but_not_on_the_slide(self):
        spec = self.title(self.spec(), 1, 'Đơn hàng vượt năng lực bếp đúng giờ ăn ca, tốn 1320 triệu đồng.')
        hits = [w for w in self.warns(spec) if 'not on this slide' in w]
        self.assertTrue(hits and '1320' in hits[0])

    def test_accent_on_what_the_title_names(self):
        spec = self.title(self.spec(), 1, 'Năng lực bếp và đơn hàng cùng tăng đúng giờ ăn ca.')
        self.assertTrue(any('the title names Năng lực bếp' in w for w in self.warns(spec)))
        self.assertFalse(self.warns(self.spec()))  # "vượt" sets orders against capacity

    def test_count_word_matches_the_chart(self):
        spec = self.title(self.spec(), 2, 'Giao trễ dồn vào ba khung cao điểm và tốn 1,8 tỷ đồng mỗi quý.')
        self.assertTrue(any("'ba khung' counts 3" in w for w in self.warns(spec)))
        self.assertEqual(validate_spec.count_word_hits('Tỷ lệ giao trễ tăng chỉ sau hai quý.', 'vi'), [])

    def test_unit_wording_in_sentences(self):
        spec = self.title(self.spec(), 0, 'Tỷ lệ giao trễ tăng 6,5 điểm chỉ sau hai quý.')
        self.assertTrue(any("'điểm phần trăm'" in w and 'slide_01.takeaway_title' in w for w in self.warns(spec)))
        spec = self.title(self.spec(), 0, 'Tỷ lệ giao trễ tăng gấp 2,6x chỉ sau hai quý.')
        self.assertTrue(any("'gấp N lần'" in w for w in self.warns(spec)))
        spec = self.title(self.spec(), 0, 'Tỷ lệ giao trễ tăng 6,5 điểm phần trăm chỉ sau hai quý.')
        self.assertFalse([w for w in self.warns(spec) if 'slide_01' in w])

    def test_title_shapes_across_the_deck(self):
        spec = self.spec()
        for i, t in enumerate(('Giao trễ tăng nhanh nhưng bếp chưa đổi lịch.', 'Đơn hàng dồn vào giờ ăn ca nhưng bếp giảm người.',
                               'Giao trễ dồn vào hai khung cao điểm nhưng tốn 1,8 tỷ đồng mỗi quý.')):
            self.title(spec, i, t)
        self.assertTrue(any("three titles in a row use the 'nhưng' shape" in w for w in self.warns(spec)))
        self.assertIsNone(validate_spec.title_shape('Giao trễ trở nên phổ biến ở mọi khung giờ.', 'vi'))
        self.assertEqual(validate_spec.title_shape('Đơn tăng nên bếp quá tải.', 'vi'), "'nên'")


class DeckVarietyChecks(CoffeeWorkspace, unittest.TestCase):
    """PAT-DSN-009 (D-125): conclusion device share and runs on 6+ content slides, layout share on 15+ (EN)."""

    def warns(self, spec):
        return [w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'PAT-DSN-009' in w]

    def grown(self):
        """The benchmark deck with two copies after its first annotation + callout slide: six content slides or more."""
        spec = self.spec()
        slides = spec['slides']
        i = next(k for k, s in enumerate(slides) if validate_spec.conclusion_device(s) == 'annotation + callout')
        for n in (1, 2):
            twin = copy.deepcopy(slides[i])
            twin['slide_id'] = f"{slides[i]['slide_id']}_twin{n}"
            slides.insert(i + n, twin)
        for k, s in enumerate(slides, start=1):
            s['slide_number'] = k
        return spec, i

    def test_benchmark_deck_raises_nothing(self):
        self.assertEqual(self.warns(self.spec()), [])

    def test_device_run_and_share(self):
        spec, i = self.grown()
        hits = self.warns(spec)
        self.assertTrue(any(w.startswith(f"{spec['slides'][i + 2]['slide_id']} ") and 'three content slides in a row' in w for w in hits))
        self.assertTrue(any(w.startswith('Deck devices') and 'annotation + callout' in w for w in hits))

    def test_parallel_set_allows_the_run(self):
        spec, i = self.grown()
        slides, j = spec['slides'], i
        while j < len(slides) and validate_spec.conclusion_device(slides[j]) == 'annotation + callout':
            slides[j]['layout_spec']['parallel_set'] = 'regions'  # the whole run, which may be longer than three
            j += 1
        hits = self.warns(spec)
        self.assertFalse([w for w in hits if 'in a row' in w])
        self.assertTrue(any(w.startswith('Deck devices') for w in hits))  # the share still counts
        self.assertFalse([w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'parallel_set' in w and 'unknown key' in w])

    def test_device_names(self):
        self.assertEqual(validate_spec.conclusion_device({'word_jobs': {}}), 'title only')
        self.assertEqual(validate_spec.conclusion_device({'word_jobs': {'recommendation_callout': {'text': ' '}}}), 'title only')
        self.assertEqual(validate_spec.conclusion_device({'word_jobs': {'recommendation_line': {'text': 'Fund it.'}}}), 'recommendation line')

    def test_layout_share_on_long_decks(self):
        def deck(n, same):
            jobs = [{'annotations': [{'text': 'a'}]}, {'recommendation_callout': {'text': 'c'}}, {}]
            return [{'slide_id': f's{k}', 'word_jobs': jobs[k % 3],
                     'layout_spec': {'layout_type': 'one_sided_right_text' if k < same else ('two_sided_paired_views', 'one_sided_left_text')[k % 2]}} for k in range(n)]
        self.assertTrue(any(w.startswith('Deck layouts') and '8 of 15' in w for w in validate_spec.deck_variety_warnings(deck(15, 8))))
        self.assertEqual(validate_spec.deck_variety_warnings(deck(15, 7)), [])
        self.assertEqual(validate_spec.deck_variety_warnings(deck(14, 14)), [])  # below fifteen content slides


class DeckVarietyChecksVi(DeckVarietyChecks):
    """PAT-DSN-009 on the Vietnamese benchmark."""
    RUN = ROOT / '50_evals/runs/bench_vi_bep_giao_do_an'


class SurveyChecks(CoffeeWorkspace, unittest.TestCase):
    """D-049: G1 placeholders, G2 duplicate titles, G3 untraced numbers, G5 ledger support, G6 accessibility."""

    def warns(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings']

    def test_g1_placeholder_text(self):
        spec = self.spec()
        spec['slides'][1]['word_jobs']['annotations'][0]['text'] = '<Annotation: what the reader should see>'
        self.assertTrue(any('placeholder text' in w and 'D-049' in w for w in self.warns(spec)))
        self.assertIsNone(validate_spec.PLACEHOLDER_RE.search('p < 0.05 and q > 1'))
        import pptx_qa
        spec['slides'][1]['word_jobs']['annotations'][0]['text'] = 'Margin: TBD'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'p.pptx')
        self.assertTrue(any('TBD' in w for w in pptx_qa.placeholder_warnings(deck)))

    def test_g2_duplicate_titles(self):
        spec = self.spec()
        spec['slides'][2]['word_jobs']['takeaway_title']['text'] = spec['slides'][1]['word_jobs']['takeaway_title']['text']
        self.assertTrue(any('repeats' in w and 'D-049' in w for w in self.warns(spec)))

    def test_g3_untraced_numbers(self):
        spec = self.spec()
        self.assertFalse([w for w in self.warns(spec) if 'D-049' in w])
        spec['slides'][1]['word_jobs']['annotations'][0]['text'] = 'Mint Chill sold 4,730 cups in 37 stores.'
        hits = [w for w in self.warns(spec) if 'match no plotted value' in w]
        self.assertTrue(hits and '4,730' in hits[0] and '37' in hits[0])
        self.assertEqual(validate_spec.untraced_numbers('more than 2.5 times', 'en', [2.585], False), [])

    def test_g5_ledger_support(self):
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        entry = {'question': 'RQ1', 'variable': 'Mint Chill', 'direction': 'negative', 'significance': 'not_tested',
                 'source_cell_ref': 'menu_yoy.csv!R2C2'}
        fm['evidence_ledger'] = [dict(entry, support='excluded', reported_on=[2]),
                                 dict(entry, variable='Hazelnut', support='conflicted', reported_on=[2]),
                                 dict(entry, variable='Cocoa', support='descriptive_only', reported_on=[2])]
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        spec = self.spec()
        spec.pop('appendix_slides', None)  # an appendix would answer the `conflicted` claim (D-049 G5)
        spec['slides'][1]['word_jobs'].pop('reading_note', None)
        spec['slides'][1]['word_jobs']['annotations'][0]['text'] = 'Cocoa Crunch fell because of the price rise.'
        warns = ' '.join(self.warns(spec))
        self.assertIn('an `excluded` claim is reported on main slide 2', warns)
        self.assertIn('a `conflicted` claim on slide 2 needs a `reading_note`', warns)
        self.assertIn('`descriptive_only` claim causally', warns)

    def test_g6_title_placeholder_alt_text_and_mixed_weight_mark(self):
        import pptx_qa
        from pptx import Presentation
        spec = self.spec()
        tt = spec['slides'][0]['word_jobs']['takeaway_title']
        tt['color_tie_spans'][0]['bold'] = False
        tt['mixed_weight_reason'] = 'test'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'a.pptx')
        self.assertEqual(pptx_qa.accessibility_warnings(deck), [])
        slide = content_slides(deck)[0]
        self.assertEqual(slide.shapes.title.name, 'pai:takeaway_title~mixed_weight')
        self.assertFalse(slide.shapes.title._element.find('.//{*}cNvPr').get('descr'))  # no internal mark in alt text
        self.assertFalse(any('mixes bold' in i for i in pptx_qa.inspect_pptx_typography(deck, 'standalone')))

class TableSlide(CoffeeWorkspace, unittest.TestCase):
    """D-055 / PAT-VIS-006: the data_table layout in the contract, validator and three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def table_slide(self, spec):
        return spec['appendix_slides'][0]

    def test_benchmark_table_is_clean(self):
        res = self.result(self.spec())
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-055' in w or 'PAT-VIS-006' in w])

    def test_structure_and_traceability_errors(self):
        spec = self.spec()
        rows = self.table_slide(spec)['table_spec']['rows']
        rows[0]['cells']['short'].pop('source_cell_ref')
        rows[1]['cells']['wait']['value'] = 9.9
        rows[2]['cells']['nope'] = {'text': 'x'}
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('Table cell is missing `source_cell_ref`', errs)
        self.assertIn('rows[r_union].wait [G4.9]', errs)
        self.assertIn("no column has `col_id` 'nope'", errs)
        spec = self.spec()
        spec['slides'][0]['table_spec'] = self.table_slide(spec)['table_spec']
        self.table_slide(spec).pop('table_spec')
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('`table_spec` belongs only on `data_table` slides', errs)
        self.assertIn('layout `data_table` requires `table_spec`', errs)

    def test_live_size_emphasis_and_decimal_warnings(self):
        spec = self.spec()
        spec['deck_meta']['delivery_mode'] = 'live'
        table_slide = spec.pop('appendix_slides')[0]
        table_slide['arc_stage'] = 'falling_action'
        table = table_slide['table_spec']
        table.pop('focal')
        table['rows'][3]['cells']['wait']['formatted_label'] = '4.90'
        spec['slides'].append(table_slide)
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('a live audience reads a table instead of listening', warns)
        self.assertIn('decimal places', warns)
        spec = self.spec()
        rows = self.table_slide(spec)['table_spec']['rows']
        rows[0], rows[1] = rows[1], rows[0]
        self.assertIn('not in the stated order', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        table = self.table_slide(spec)['table_spec']
        table['rows'] = table['rows'] + [dict(r, row_id=r['row_id'] + '_b') for r in table['rows']]
        self.assertIn('keep a slide table to', ' '.join(self.result(spec)['warnings']))
        self.assertEqual([w for w in self.result(self.spec())['warnings'] if 'live audience' in w], [])  # appendix is exempt

    def test_chart_in_disguise_and_table_numbers_count_as_shown(self):
        spec = self.spec()
        slide = self.table_slide(spec)
        slide['table_spec']['columns'] = slide['table_spec']['columns'][:1] + slide['table_spec']['columns'][3:]
        slide['table_spec']['column_groups'] = []
        for row in slide['table_spec']['rows'] + [slide['table_spec']['summary_row']]:
            row['cells'] = {k: v for k, v in row['cells'].items() if k in ('store', 'short')}
        slide['word_jobs']['takeaway_title']['text'] = 'Harbor Street has the highest barista gap.'
        self.assertIn('a bar or line chart shows that faster', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        self.table_slide(spec)['word_jobs']['takeaway_title']['text'] = 'Harbor Street is short 3 baristas and waits 6.8 minutes.'
        self.assertFalse([w for w in self.result(spec)['warnings'] if 'match no plotted value' in w])

    def test_pptx_html_and_preview_agree(self):
        from pptx import Presentation
        import pptx_qa
        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 't.pptx')
        frame = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes if sh.name == 'pai:data_table')
        tbl = frame.table
        self.assertTrue(tbl.first_row)
        self.assertFalse(tbl.horz_banding)
        model = pptx_renderer.table_model(self.table_slide(spec))
        body = [[c.text for c in row.cells] for row in list(tbl.rows)[2:]]
        self.assertEqual(body, [r['texts'] for r in model['rows']])
        self.assertEqual(frame._element.find('.//{*}cNvPr').get('descr'), 'Flagship store scorecard, FY2025')
        self.assertEqual([i for i in pptx_qa.inspect_pptx_typography(deck, 'standalone') if 'D-055' in i or 'table text' in i], [])
        out = html_renderer.compile_html(spec, self.work / 't.html').read_text(encoding='utf-8')
        self.assertIn('<caption>Flagship store scorecard, FY2025</caption>', out)
        self.assertIn('<th scope="colgroup" colspan="2" class="group">Customers</th>', out)
        for text in model['rows'][0]['texts'][1:]:
            self.assertIn(f'>{text}</td>', out)
        pngs = html_renderer.export_slide_pngs(spec, self.work / 'png')
        self.assertTrue(pngs[-1].exists())

    def test_overflow_and_vietnamese_headers(self):
        import pptx_qa
        spec = self.spec()
        spec['deck_meta']['deck_language'] = 'vi'
        table = self.table_slide(spec)['table_spec']
        table['columns'][2]['header'] = 'Thời gian chờ trung bình của khách hàng tại quầy (phút)'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'vi.pptx')
        self.assertEqual([i for i in pptx_qa.inspect_pptx_typography(deck, 'standalone', deck_language='vi') if 'D-055' in i], [])
        table['rows'][0]['cells']['store']['text'] = 'Supercalifragilisticexpialidocious' * 4
        deck = pptx_renderer.compile_pptx(spec, self.work / 'long.pptx')
        self.assertTrue(any('does not fit its column' in i for i in pptx_qa.inspect_pptx_typography(deck, 'standalone')))


class HeatmapTable(CoffeeWorkspace, unittest.TestCase):
    """D-068 / PAT-VIS-006: heatmap fills on the table slide in the validator and the three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def table(self, spec):
        return spec['appendix_slides'][0]['table_spec']

    def model(self, spec):
        return pptx_renderer.table_model(spec['appendix_slides'][0], spec['deck_meta'])

    def test_benchmark_heatmap_is_clean_and_fills_follow_dark_end(self):
        spec = self.spec()
        res = self.result(spec)
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-068' in w])
        model = self.model(spec)
        self.assertTrue(model['has_heat'])
        self.assertIsNone(model['key'])  # per-column scales carry no key
        harbor, hillcrest = model['rows'][0], model['rows'][7]
        self.assertEqual(harbor['fills'][1], harbor['fills'][2])  # sales (dark low) and wait (dark high): Harbor is darkest in both
        self.assertNotEqual(harbor['fills'][1], hillcrest['fills'][1])
        self.assertIsNone(harbor['fills'][0])  # the key column is never shaded
        summary = model['rows'][-1]
        self.assertTrue(summary['summary'] and set(summary['fills']) == {None})
        self.assertFalse(any(r['focal'][j] for r in model['rows'] for j in range(1, 4)))  # shaded cells keep the heat ink
        self.table(spec)['heatmap']['columns'][0]['dark_end'] = 'high'
        flipped = self.model(spec)
        self.assertNotEqual(flipped['rows'][0]['fills'][1], harbor['fills'][1])

    def test_ink_reaches_contrast(self):
        import table_heatmap
        from color_contrast import contrast_ratio
        spec = self.spec()
        cells = table_heatmap.heatmap_cells(self.table(spec), spec['deck_meta'])
        for fill, ink in cells['fills'].values():
            self.assertGreaterEqual(contrast_ratio(ink, fill), 4.5)
        self.assertEqual(cells['notes'], [])

    def test_shared_scale_draws_a_key_and_validates_units(self):
        from pptx import Presentation
        spec = self.spec()
        table = self.table(spec)
        table['heatmap'] = {'scale': 'shared', 'steps': 5, 'columns': [{'col_id': 'wait', 'dark_end': 'high', 'unit': 'min'}, {'col_id': 'short', 'dark_end': 'high', 'unit': 'min'}]}
        self.assertEqual(self.result(spec)['errors'], [])
        model = self.model(spec)
        self.assertEqual(len(model['key']['colours']), 5)
        self.assertEqual(model['key']['edge_labels'][0], '0.0')
        self.assertEqual(model['key']['unit'], 'min')
        deck = pptx_renderer.compile_pptx(spec, self.work / 'k.pptx')
        shapes = [sh for sl in Presentation(str(deck)).slides for sh in sl.shapes]
        self.assertEqual(len([sh for sh in shapes if sh.name == 'pai:heat_key']), 5)
        out = html_renderer.compile_html(spec, self.work / 'k.html').read_text(encoding='utf-8')
        self.assertIn('class="heat-key"', out)
        last = model['key']['edge_labels'][-1]   # run 4: the last label was clipped; half its width is left beside the scale
        self.assertIn(f'class="heat-scale" style="margin-right: {len(last) / 2 + 0.3:g}ch"', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'kpng')[-1].exists())
        table['heatmap']['columns'][1]['unit'] = 'people'
        self.assertIn('needs the same `unit`', ' '.join(self.result(spec)['errors']))
        table['heatmap']['columns'][1].update({'unit': 'min', 'dark_end': 'low'})
        self.assertIn('one `dark_end`', ' '.join(self.result(spec)['errors']))

    def test_diverging_column_and_steps(self):
        spec = self.spec()
        table = self.table(spec)
        table['heatmap']['columns'][0].update({'scale_type': 'diverging', 'midpoint': 0})
        self.assertEqual(self.result(spec)['errors'], [])
        fills = [r['fills'][1] for r in self.model(spec)['rows'][:8]]
        self.assertGreaterEqual(len(set(fills)), 4)
        table['heatmap']['columns'][0]['midpoint'] = 50
        self.assertIn('lies outside the data', ' '.join(self.result(spec)['errors']))
        table['heatmap']['columns'][0]['midpoint'] = 0
        table['heatmap']['steps'] = 4
        self.assertIn('odd number of steps', ' '.join(self.result(spec)['errors']))
        table['heatmap']['steps'] = 9
        self.assertIn('`steps` must be 0', ' '.join(self.result(spec)['errors']))

    def test_renderers_agree_on_the_fills(self):
        from pptx import Presentation
        spec = self.spec()
        model = self.model(spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'h.pptx')
        frame = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes if sh.name == 'pai:data_table')
        row = list(frame.table.rows)[2]  # group row, header row, then the first data row
        self.assertEqual(str(row.cells[1].fill.fore_color.rgb), model['rows'][0]['fills'][1].lstrip('#'))
        out = html_renderer.compile_html(spec, self.work / 'h.html').read_text(encoding='utf-8')
        self.assertIn(f'style="background: {model["rows"][0]["fills"][1]}; color: {model["rows"][0]["inks"][1]}"', out)
        self.assertIn('class="data-table heat"', out)

    def test_grey_ramp_without_a_comparison_colour(self):
        import table_heatmap
        spec = self.spec()
        spec['deck_meta']['colour_kit'] = 'brand'
        cells = table_heatmap.heatmap_cells(self.table(spec), spec['deck_meta'])
        self.assertIn('grey ramp', ' '.join(cells['notes']))


class ProcessFlow(CoffeeWorkspace, unittest.TestCase):
    """D-069 / PAT-VIS-009: the diagram layout, the process flow type, the geometry check and the three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def slide(self, spec):
        return next(s for s in spec['appendix_slides'] if (s.get('layout_spec') or {}).get('layout_type') == 'diagram')

    def block(self, spec):
        return self.slide(spec)['diagram_spec']['process_flow']

    def test_benchmark_diagram_is_clean(self):
        res = self.result(self.spec())
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-069' in w])

    def test_structure_and_traceability_errors(self):
        spec = self.spec()
        block = self.block(spec)
        block['steps'][0].pop('source_cell_ref')
        block['steps'][1]['source_cell_ref'] = 'missing_file.md!Heading'
        for st in block['steps']:
            st.pop('focal', None)
        self.slide(spec)['diagram_spec'].pop('alt_text')
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('needs its `source_cell_ref`', errs)
        self.assertIn("source file 'missing_file.md' not found", errs)
        self.assertIn('mark one or two focal steps', errs)
        self.assertIn('needs `alt_text`', errs)
        spec = self.spec()
        spec['slides'][0]['diagram_spec'] = self.slide(spec)['diagram_spec']
        self.slide(spec).pop('diagram_spec')
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('`diagram_spec` belongs only on `diagram` slides', errs)
        self.assertIn('layout `diagram` requires `diagram_spec`', errs)

    def test_budget_and_live_warnings(self):
        spec = self.spec()
        block = self.block(spec)
        block['steps'] = block['steps'] + [{'step_id': f'extra_{i}', 'label': f'Extra {i}'} for i in range(3)]
        self.assertIn('a slide holds 3-6', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        spec['deck_meta']['delivery_mode'] = 'live'
        slide = spec['appendix_slides'].pop(spec['appendix_slides'].index(self.slide(spec)))
        slide['arc_stage'] = 'falling_action'
        spec['slides'].append(slide)
        self.assertIn('reads a diagram before it hears it', ' '.join(self.result(spec)['warnings']))

    def test_geometry_check_catches_adversarial_layouts(self):
        import diagrams
        box = (0.6, 1.5, 12.0, 5.0)
        a = {'kind': 'rect', 'id': 'a', 'x': 1.0, 'y': 2.0, 'w': 2.0, 'h': 1.0}
        b = {'kind': 'rect', 'id': 'b', 'x': 6.0, 'y': 2.0, 'w': 2.0, 'h': 1.0}
        wall = {'kind': 'rect', 'id': 'wall', 'x': 4.0, 'y': 1.6, 'w': 0.5, 'h': 2.5}
        link = {'kind': 'connector', 'id': 'a__b', 'from': 'a', 'to': 'b', 'from_site': 3, 'to_site': 1}
        self.assertEqual(diagrams.geometry_issues([a, b, link], box), [])
        self.assertIn('connector passes through wall', ' '.join(diagrams.geometry_issues([a, b, wall, link], box)))
        self.assertIn('a and c: overlap', ' '.join(diagrams.geometry_issues([a, dict(b, id='c', x=2.5), link], box)))
        self.assertIn('lies outside the slide body', ' '.join(diagrams.geometry_issues([dict(a, x=-1.0)], box)))
        self.assertIn('connector end is missing', ' '.join(diagrams.geometry_issues([a, link], box)))

    def test_long_text_is_flagged(self):
        spec = self.spec()
        self.block(spec)['steps'][0]['label'] = 'Approve the budget for the barista hiring programme across all flagship stores this year ' * 4
        self.assertIn('its text needs', ' '.join(self.result(spec)['errors']))

    def test_pptx_connectors_are_glued_and_outputs_agree(self):
        from pptx import Presentation
        import pptx_qa
        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'p.pptx')
        self.assertEqual(pptx_qa.inspect_pptx_diagrams(deck), [])
        group = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes if sh.name == 'pai:diagram')
        self.assertTrue(group._element.find('.//{*}cNvPr').get('descr'))
        names = [c.name for c in group.shapes]
        self.assertEqual(len([n for n in names if n.startswith('pai:dg_connector_')]), 4)
        broken = self.work / 'broken.pptx'
        # a deck whose connector lost its end glue is reported
        prs = Presentation(str(deck))
        g = next(sh for sl in prs.slides for sh in sl.shapes if sh.name == 'pai:diagram')
        c = next(ch for ch in g.shapes if ch.name.startswith('pai:dg_connector_'))
        cx = c._element.find('.//{*}cNvCxnSpPr')
        cx.remove(cx.find('{*}endCxn'))
        prs.save(str(broken))
        self.assertIn('not glued to a shape at both ends', ' '.join(pptx_qa.inspect_pptx_diagrams(broken)))
        out = html_renderer.compile_html(spec, self.work / 'p.html').read_text(encoding='utf-8')
        self.assertIn('class="diagram-svg"', out)
        self.assertIn('role="img"', out)
        for label in ('Approve budget', 'Open the roles', 'Train on shift'):
            self.assertIn(f'>{label}</text>', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'ppng')[-1].exists())

    def test_numbered_style_has_no_arrows_and_reveal_filters(self):
        import diagrams
        spec = self.spec()
        self.block(spec)['style'] = 'numbered'
        slide = self.slide(spec)
        model = diagrams.diagram_model(slide, spec['deck_meta'], (0.6, 1.5, 12.13, 5.0))
        self.assertEqual([it for it in model['items'] if it['kind'] == 'connector'], [])
        self.assertEqual(len([it for it in model['items'] if it.get('role') == 'badge']), 5)
        self.assertEqual(self.result(spec)['errors'], [])
        spec = self.spec()
        slide = self.slide(spec)
        part = diagrams.diagram_model(slide, spec['deck_meta'], (0.6, 1.5, 12.13, 5.0), ['budget', 'open_roles'])
        self.assertEqual(sorted(it['id'] for it in part['items'] if it.get('role') == 'step'), ['budget', 'open_roles'])
        self.assertEqual(len([it for it in part['items'] if it['kind'] == 'connector']), 1)


class TimelineDiagram(CoffeeWorkspace, unittest.TestCase):
    """D-069 / PAT-VIS-009 / ANTI-VIS-004: the timeline type, dated positions, both forms, today marker and checks."""
    REF = 'source_report.md!Recruiting plan for the 22 open barista roles'

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def slide(self, spec):
        return next(s for s in spec['appendix_slides'] if (s['diagram_spec']['diagram_type'] if s.get('diagram_spec') else '') == 'timeline')

    def block(self, spec):
        return self.slide(spec)['diagram_spec']['timeline']

    def model(self, spec, visible=None):
        import diagrams
        return diagrams.diagram_model(self.slide(spec), spec['deck_meta'], (0.6, 1.5, 12.13, 5.0), visible)

    def bars(self, spec):
        block = self.block(spec)
        block['form'] = 'bars'
        block['today'] = '2026-04-10'
        block['items'] = [
            {'item_id': 'screen', 'label': 'Post and screen roles', 'start': '2026-02-01', 'end': '2026-03-15', 'source_cell_ref': self.REF},
            {'item_id': 'wave1', 'label': 'Wave 1: hire and onboard', 'start': '2026-03-15', 'end': '2026-04-30', 'source_cell_ref': self.REF},
            {'item_id': 'wave2', 'label': 'Wave 2: hire and onboard', 'start': '2026-04-30', 'end': '2026-06-30', 'focal': True, 'source_cell_ref': self.REF},
            {'item_id': 'review', 'label': '90-day review', 'date': '2026-09-15', 'source_cell_ref': self.REF},
        ]

    def test_benchmark_timeline_is_clean(self):
        res = self.result(self.spec())
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-069' in w])

    def test_positions_follow_the_dates(self):
        spec = self.spec()
        dots = {it['id']: it for it in self.model(spec)['items'] if it.get('role') == 'milestone'}
        centre = lambda it: it['x'] + it['w'] / 2  # noqa: E731
        span = centre(dots['review']) - centre(dots['budget'])
        days = (date(2026, 9, 15) - date(2026, 1, 15)).days
        for key, d in (('open_roles', date(2026, 2, 1)), ('wave1', date(2026, 3, 15)), ('trained', date(2026, 3, 31)), ('filled', date(2026, 6, 30))):
            want = centre(dots['budget']) + span * (d - date(2026, 1, 15)).days / days
            self.assertAlmostEqual(centre(dots[key]), want, places=3)
        self.assertEqual(self.model(spec)['issues'], [])

    def test_errors_for_dates_kinds_and_sources(self):
        spec = self.spec()
        block = self.block(spec)
        block['items'][0]['date'] = '2025-12-01'
        block['items'][1]['source_cell_ref'] = ''
        block['items'][2].pop('date')
        block['items'][2].update({'start': '2026-03-01', 'end': '2026-04-01'})
        for it in block['items']:
            it.pop('focal', None)
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('lies outside the axis', errs)
        self.assertIn('needs its `source_cell_ref`', errs)
        self.assertIn('milestones form takes dated milestones', errs)
        self.assertIn('mark one or two focal items', errs)
        spec = self.spec()
        self.block(spec)['end'] = '2025-12-31'
        self.assertIn('`end` must be after `start`', ' '.join(self.result(spec)['errors']))

    def test_budget_ticks_and_today_warnings(self):
        spec = self.spec()
        block = self.block(spec)
        block['unit'] = 'week'
        block['today'] = '2027-01-01'
        block['items'] += [{'item_id': f'm{i}', 'label': f'Extra {i}', 'date': '2026-05-01', 'source_cell_ref': self.REF} for i in range(3)]
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('choose a coarser `unit`', warns)
        self.assertIn('`today` lies outside the axis', warns)
        self.assertIn('a slide holds up to 8', warns)

    def test_bars_form_today_marker_and_renderers(self):
        from pptx import Presentation
        spec = self.spec()
        self.bars(spec)
        self.assertEqual(self.result(spec)['errors'], [])
        items = self.model(spec)['items']
        self.assertEqual(len([it for it in items if it.get('role') == 'bar']), 3)
        self.assertEqual(len([it for it in items if it['kind'] == 'diamond']), 1)
        self.assertTrue(any(it['id'] == 'today' and it.get('dash') for it in items))
        self.assertEqual(self.model(spec)['issues'], [])
        deck = pptx_renderer.compile_pptx(spec, self.work / 'b.pptx')
        groups = [sh for sl in Presentation(str(deck)).slides for sh in sl.shapes if sh.name == 'pai:diagram']
        self.assertTrue(any(ch.name.startswith('pai:dg_line_today') for g in groups for ch in g.shapes))
        out = html_renderer.compile_html(spec, self.work / 'b.html').read_text(encoding='utf-8')
        self.assertIn('stroke-dasharray', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'bpng')[-1].exists())

    def test_reveal_filters_the_milestones(self):
        spec = self.spec()
        part = self.model(spec, ['budget', 'open_roles'])
        self.assertEqual(sorted(it['id'] for it in part['items'] if it.get('role') == 'milestone'), ['budget', 'open_roles'])
        self.assertTrue(all(it['id'].split('__')[0] in ('budget', 'open_roles') for it in part['items'] if it.get('reveal')))


class MatrixDiagram(CoffeeWorkspace, unittest.TestCase):
    """D-069 / SRC-SWD-011 §15: the 2×2 matrix, both variants, the axis band, labels clear of the axes and the checks."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def slide(self, spec):
        return next(s for s in spec['appendix_slides'] if s.get('diagram_spec') and s['diagram_spec']['diagram_type'] == 'matrix_2x2')

    def block(self, spec):
        return self.slide(spec)['diagram_spec']['matrix_2x2']

    def model(self, spec, visible=None):
        import diagrams
        return diagrams.diagram_model(self.slide(spec), spec['deck_meta'], (0.6, 1.5, 12.13, 5.0), visible)

    def scenario(self, spec):
        block = self.block(spec)
        block['variant'] = 'scenario'
        block.pop('items')
        block['x_axis'] = {'title': 'Hiring pace', 'low_label': 'Slow', 'high_label': 'Fast'}
        block['y_axis'] = {'title': 'Demand', 'low_label': 'Weak', 'high_label': 'Strong'}
        block['cells'] = [
            {'cell_id': 'tl', 'name': 'Missed upside', 'description': 'Demand is strong; hiring lags'},
            {'cell_id': 'tr', 'name': 'Recover fast', 'description': 'Demand is strong; hiring keeps pace', 'focal': True},
            {'cell_id': 'bl', 'name': 'Slow drift', 'description': 'Demand is weak; hiring lags'},
            {'cell_id': 'br', 'name': 'Overstaffed', 'description': 'Demand is weak; hiring keeps pace'},
        ]

    def test_benchmark_matrix_is_clean_and_labels_avoid_the_axes(self):
        spec = self.spec()
        res = self.result(spec)
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-069' in w])
        model = self.model(spec)
        self.assertEqual(model['issues'], [])
        px = 0.6 + 2.0
        pw = 12.13 - 2.0 - 0.4
        py = 1.5 + 0.1
        ph = 5.0 - 0.75
        for it in model['items']:
            if it.get('role') == 'item_label':
                self.assertFalse(it['x'] < px + pw / 2 < it['x'] + it['w'], it['id'])
                self.assertFalse(it['y'] < py + ph / 2 < it['y'] + it['h'], it['id'])

    def test_errors_for_axes_focal_and_sources(self):
        spec = self.spec()
        block = self.block(spec)
        block['items'][0]['y'] = 0.52
        block['items'][1].pop('source_cell_ref')
        for it in block['items']:
            it.pop('focal', None)
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('sits on the axis', errs)
        self.assertIn('needs its `source_cell_ref`', errs)
        self.assertIn('mark one or two focal items', errs)
        spec = self.spec()
        self.block(spec)['items'] = self.block(spec)['items'][:2]
        self.assertIn('at least three items', ' '.join(self.result(spec)['errors']))
        spec = self.spec()
        self.block(spec)['cells'] = [{'cell_id': 'tl', 'name': 'Scenario 1'}]
        self.assertIn('has `items`, not `cells`', ' '.join(self.result(spec)['errors']))

    def test_judgement_placements_and_budget_warn(self):
        spec = self.spec()
        block = self.block(spec)
        for it in block['items']:
            it['placement_basis'] = 'judgement'
        block['items'] += [{'item_id': f'x{i}', 'label': f'Extra {i}', 'x': 0.1 + 0.05 * i, 'y': 0.9, 'placement_basis': 'judgement'} for i in range(5)]
        block['x_axis']['low_label'] = 'Quick and cheap to do'
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('some placements are judgements', warns)
        self.assertIn('a slide holds up to 10', warns)
        self.assertIn('one word at each axis tip', warns)

    def test_scenario_variant(self):
        from pptx import Presentation
        spec = self.spec()
        self.scenario(spec)
        self.assertEqual(self.result(spec)['errors'], [])
        cells = [it for it in self.model(spec)['items'] if it.get('role') == 'cell']
        self.assertEqual(sorted(c['id'] for c in cells), ['bl', 'br', 'tl', 'tr'])
        self.assertEqual([c['id'] for c in cells if c.get('focal')], ['tr'])
        self.assertEqual(self.model(spec)['issues'], [])
        deck = pptx_renderer.compile_pptx(spec, self.work / 's.pptx')
        group = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes if sh.name == 'pai:diagram' and any(ch.name == 'pai:dg_tl' for ch in sh.shapes))
        self.assertEqual(len([ch for ch in group.shapes if ch.name in ('pai:dg_tl', 'pai:dg_tr', 'pai:dg_bl', 'pai:dg_br')]), 4)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'spng')[-1].exists())
        block = self.block(spec)
        block['cells'][0]['focal'] = True
        self.assertIn('exactly one cell is focal', ' '.join(self.result(spec)['errors']))
        block['cells'][0].pop('focal')
        block['cells'][1]['name'] = 'Missed upside'
        self.assertIn('every cell needs its own name', ' '.join(self.result(spec)['errors']))
        block['cells'][1]['name'] = 'Recover fast'
        block['cells'].pop()
        self.assertIn('exactly four cells', ' '.join(self.result(spec)['errors']))

    def test_renderers_and_reveal(self):
        spec = self.spec()
        out = html_renderer.compile_html(spec, self.work / 'm.html').read_text(encoding='utf-8')
        self.assertIn('>Fill 22 barista roles</text>', out)
        part = self.model(spec, ['fill_roles'])
        self.assertEqual(sorted(it['id'] for it in part['items'] if it.get('role') == 'item'), ['fill_roles'])
        self.assertTrue(any(it['id'] == 'plot' for it in part['items']))  # the frame and axes stay


class DecisionFlow(CoffeeWorkspace, unittest.TestCase):
    """D-071 / PAT-VIS-009 / PAT-DSN-006: the decision flowchart, elbow routes, answers at the exit and the elbow-aware geometry check."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def slide(self, spec):
        return next(s for s in spec['appendix_slides'] if (s.get('diagram_spec') or {}).get('diagram_type') == 'decision_flow')

    def block(self, spec):
        return self.slide(spec)['diagram_spec']['decision_flow']

    def test_benchmark_flow_is_clean(self):
        import diagrams
        spec = self.spec()
        res = self.result(spec)
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-071' in w])
        main, place, problems = diagrams.flow_paths(self.block(spec))
        self.assertEqual(main, ['applied', 'experienced', 'trial', 'passed', 'offer'])
        self.assertEqual(place['cohort'], (2, 1))
        self.assertEqual(problems, [])

    def test_structure_errors(self):
        spec = self.spec()
        block = self.block(spec)
        block['edges'][1].pop('answer')
        block['edges'].append({'from': 'trial', 'to': 'reapply'})
        block['edges'].append({'from': 'passed', 'to': 'ghost', 'answer': 'Maybe'})
        for n in block['nodes']:
            n.pop('focal', None)
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('label the exit to `trial` with its answer', errs)
        self.assertIn('only a decision branches', errs)
        self.assertIn('`to: ghost`, which is not a node', errs)
        self.assertIn('mark one or two focal nodes', errs)
        spec = self.spec()
        block = self.block(spec)
        block['edges'].append({'from': 'passed', 'to': 'applied', 'answer': 'Retry'})
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('loops back cannot be drawn', errs)
        spec = self.spec()
        block = self.block(spec)
        block['edges'] = [e for e in block['edges'] if e['to'] != 'cohort']
        self.assertIn('not reached from the main path', ' '.join(self.result(spec)['errors']))

    def test_budget_and_long_answer_warnings(self):
        spec = self.spec()
        block = self.block(spec)
        block['edges'][1]['answer'] = 'Yes, two years or more'
        block['nodes'] += [{'node_id': f'extra_{i}', 'kind': 'step', 'label': f'Extra {i}'} for i in range(3)]
        block['edges'] = [e for e in block['edges'] if e['from'] != 'passed'] + [{'from': 'passed', 'to': 'extra_0', 'answer': 'Yes'}, {'from': 'passed', 'to': 'reapply', 'answer': 'No'},
                                                                                {'from': 'extra_0', 'to': 'extra_1'}, {'from': 'extra_1', 'to': 'extra_2'}, {'from': 'extra_2', 'to': 'offer'}]
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('longer than 14 characters', warns)
        self.assertIn('a slide holds up to 9', warns)
        self.assertIn('the main path has 8 nodes', warns)

    def test_geometry_check_catches_adversarial_routes(self):
        import diagrams
        box = (0.6, 1.5, 12.0, 5.0)
        a = {'kind': 'rect', 'id': 'a', 'x': 1.0, 'y': 2.0, 'w': 2.0, 'h': 1.0}
        b = {'kind': 'rect', 'id': 'b', 'x': 6.0, 'y': 4.5, 'w': 2.0, 'h': 1.0}
        ell = {'kind': 'connector', 'id': 'a__b', 'from': 'a', 'to': 'b', 'from_site': 3, 'to_site': 0, 'route': 'hv'}
        self.assertEqual(diagrams.connector_points(ell, {'a': a, 'b': b}), [(3.0, 2.5), (7.0, 2.5), (7.0, 4.5)])
        self.assertEqual(diagrams.geometry_issues([a, b, ell], box), [])
        wall = {'kind': 'rect', 'id': 'wall', 'x': 6.5, 'y': 3.2, 'w': 1.0, 'h': 0.8}
        self.assertIn('connector passes through wall', ' '.join(diagrams.geometry_issues([a, b, wall, ell], box)))
        diag = dict(ell, id='diag', route='straight')
        self.assertIn('diag: connector runs diagonally', ' '.join(diagrams.geometry_issues([a, b, diag], box)))
        c = {'kind': 'rect', 'id': 'c', 'x': 9.0, 'y': 2.0, 'w': 2.0, 'h': 1.0}
        twin = {'kind': 'connector', 'id': 'a__c', 'from': 'a', 'to': 'c', 'from_site': 3, 'to_site': 1}
        issues = ' '.join(diagrams.geometry_issues([a, b, c, ell, twin], box))
        self.assertIn('connectors share a route', issues)
        self.assertIn('connectors meet at one point', issues)
        bus = [dict(ell, bus='a'), dict(twin, bus='a')]
        self.assertNotIn('share a route', ' '.join(diagrams.geometry_issues([a, b, c] + bus, box)))
        label = {'kind': 'text', 'id': 'ans', 'role': 'answer', 'x': 4.0, 'y': 2.4, 'w': 0.5, 'h': 0.3}
        self.assertIn('ans: the label touches connector a__b', ' '.join(diagrams.geometry_issues([a, b, ell, label], box)))

    def test_pptx_routes_html_and_png(self):
        from pptx import Presentation
        import pptx_qa
        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'f.pptx')
        self.assertEqual(pptx_qa.inspect_pptx_diagrams(deck), [])
        group = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes
                     if sh.name == 'pai:diagram' and any(c.name == 'pai:dg_connector_cohort__trial' for c in sh.shapes))
        conns = {c.name.replace('pai:dg_connector_', ''): c._element for c in group.shapes if c.name.startswith('pai:dg_connector_')}
        self.assertEqual(len(conns), 7)
        prst = lambda el: el.find('.//{*}prstGeom').get('prst')  # noqa: E731
        self.assertEqual(prst(conns['cohort__trial']), 'bentConnector2')
        self.assertEqual(prst(conns['applied__experienced']), 'bentConnector3')  # aligned ends: a zero-height elbow, so hand moves stay square
        self.assertEqual(conns['experienced__cohort'].find('.//{*}xfrm').get('rot'), '5400000')
        names = [c.name for c in group.shapes]
        self.assertIn('pai:dg_experienced__cohort__answer', names)
        self.assertTrue(any(c.name == 'pai:dg_applied' and c.auto_shape_type is not None for c in group.shapes))
        out = html_renderer.compile_html(spec, self.work / 'f.html').read_text(encoding='utf-8')
        self.assertIn('<polyline', out)
        ids = re.findall(r'<marker id="([^"]+)"', out)
        self.assertEqual(len(ids), len(set(ids)))  # page-wide ids: a shared id would borrow a hidden slide's marker
        for label in ('Barista experience?', 'Training cohort', 'Yes', 'No'):
            self.assertIn(f'>{label}</text>', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'fpng')[-1].exists())

    def test_reveal_filters_nodes_connectors_and_answers(self):
        import diagrams
        spec = self.spec()
        part = diagrams.diagram_model(self.slide(spec), spec['deck_meta'], (0.6, 1.5, 12.13, 5.0), ['applied', 'experienced', 'trial'])
        self.assertEqual(sorted(it['id'] for it in part['items'] if it.get('role') == 'node'), ['applied', 'experienced', 'trial'])
        self.assertEqual(len([it for it in part['items'] if it['kind'] == 'connector']), 2)
        self.assertEqual([it['id'] for it in part['items'] if it.get('role') == 'answer'], ['experienced__trial__answer'])


class SwimlaneDiagram(CoffeeWorkspace, unittest.TestCase):
    """D-071 3A / PAT-VIS-009: owner lanes, hand-offs kept in their column, the focal hand-off and its checks."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def slide(self, spec):
        return next(s for s in spec['appendix_slides'] if (s.get('diagram_spec') or {}).get('diagram_type') == 'swimlane')

    def block(self, spec):
        return self.slide(spec)['diagram_spec']['swimlane']

    def model(self, spec):
        import diagrams
        return diagrams.diagram_model(self.slide(spec), spec['deck_meta'], (0.6, 1.5, 12.13, 5.0))

    def test_benchmark_swimlane_is_clean_and_keeps_hand_offs_in_their_column(self):
        import diagrams
        spec = self.spec()
        res = self.result(spec)
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-071' in w])
        self.assertEqual(diagrams.swim_columns(self.block(spec)), {'request': 0, 'post': 0, 'screen': 1, 'trial': 1, 'decide': 2, 'offer': 2})
        conns = {it['id']: it for it in self.model(spec)['items'] if it['kind'] == 'connector'}
        self.assertEqual(conns['screen__trial']['route'], 'straight')
        self.assertEqual(conns['trial__decide']['route'], 'hvh')
        self.assertNotEqual(conns['screen__trial']['colour'], conns['post__screen']['colour'])
        self.assertEqual(self.model(spec)['issues'], [])

    def test_editorial_boxes_fill_their_column(self):
        import diagrams
        spec = self.spec()
        spec['deck_meta']['design_system'] = 'editorial'
        steps = [it for it in self.model(spec)['items'] if it.get('role') == 'step']
        xs = sorted({round(it['x'], 3) for it in steps})
        pitch = xs[1] - xs[0]
        self.assertGreaterEqual(steps[0]['w'], diagrams.SWIM_BOX_SHARE * pitch - 0.01)
        self.assertGreaterEqual(pitch - steps[0]['w'], diagrams.FLOW_GAP_MIN - 0.01)
        self.assertEqual(self.model(spec)['issues'], [])

    def test_a_blocked_column_moves_the_hand_off_on(self):
        import diagrams
        block = {'lanes': [{'lane_id': 'a'}, {'lane_id': 'b'}, {'lane_id': 'c'}],
                 'steps': [{'step_id': 's1', 'lane_id': 'b'}, {'step_id': 's2', 'lane_id': 'a'}, {'step_id': 's3', 'lane_id': 'c'}]}
        # s2 keeps column 0 above s1; s3 cannot pass through s1 in lane b, so it moves to column 1
        self.assertEqual(diagrams.swim_columns(block), {'s1': 0, 's2': 0, 's3': 1})

    def test_structure_errors_and_budget_warnings(self):
        spec = self.spec()
        block = self.block(spec)
        block['steps'][1]['lane_id'] = 'finance'
        block['focal_handoff'] = {'from': 'request', 'to': 'screen', 'label': '5-day wait'}
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('`finance` is not a lane', errs)
        self.assertIn('two consecutive steps in different lanes', errs)
        spec = self.spec()
        block = self.block(spec)
        block.pop('focal_handoff')
        self.assertIn('mark one or two focal elements', ' '.join(self.result(spec)['errors']))
        spec = self.spec()
        block = self.block(spec)
        block['focal_handoff']['label'] = 'Five working days'
        block['lanes'] += [{'lane_id': f'x{i}', 'name': f'Extra {i}'} for i in range(2)]
        block['steps'] += [{'step_id': 'extra', 'lane_id': 'x0', 'label': 'Extra step'}]
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('longer than 14 characters', warns)
        self.assertIn('5 lanes; a slide holds up to 4', warns)
        self.assertIn('7 steps; a slide holds up to 6', warns)
        self.assertIn('a lane without steps', warns)

    def test_renderers(self):
        from pptx import Presentation
        import pptx_qa
        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'w.pptx')
        self.assertEqual(pptx_qa.inspect_pptx_diagrams(deck), [])
        group = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes
                     if sh.name == 'pai:diagram' and any(c.name == 'pai:dg_lane_trainer' for c in sh.shapes))
        conns = [c for c in group.shapes if c.name.startswith('pai:dg_connector_')]
        self.assertEqual(len(conns), 5)
        self.assertIn('pai:dg_screen__trial__label', [c.name for c in group.shapes])
        out = html_renderer.compile_html(spec, self.work / 'w.html').read_text(encoding='utf-8')
        for label in ('Regional trainer', 'Send offer', '5-day wait'):
            self.assertIn(f'>{label}</text>', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'wpng')[-1].exists())


class TreeDiagram(CoffeeWorkspace, unittest.TestCase):
    """D-071 4A/4B / PAT-VIS-009: bus trees in both directions, the additive check, focal rule and budgets."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def slide(self, spec):
        return next(s for s in spec['appendix_slides'] if (s.get('diagram_spec') or {}).get('diagram_type') == 'tree')

    def block(self, spec):
        return self.slide(spec)['diagram_spec']['tree']

    def model(self, spec):
        import diagrams
        return diagrams.diagram_model(self.slide(spec), spec['deck_meta'], (0.6, 1.5, 12.13, 5.0))

    def deepen(self, block):
        block['nodes'] += [{'node_id': 'quit', 'parent': 'baristas', 'label': 'Resignations', 'value': 14, 'value_label': '14 roles', 'source_cell_ref': 'roles.csv!R2C2:R2C3'},
                           {'node_id': 'slow', 'parent': 'baristas', 'label': 'Slow hiring', 'value': 8, 'value_label': '8 roles', 'source_cell_ref': 'roles.csv!R2C2:R2C3'}]

    def test_benchmark_tree_is_clean_with_one_bus(self):
        spec = self.spec()
        res = self.result(spec)
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-071' in w])
        model = self.model(spec)
        self.assertEqual(model['issues'], [])
        conns = [it for it in model['items'] if it['kind'] == 'connector']
        self.assertEqual({c['bus'] for c in conns}, {'gap'})
        self.assertTrue(all(not c['arrow'] for c in conns))
        self.assertEqual({c['route'] for c in conns}, {'hvh'})

    def test_down_direction_uses_rotated_elbows(self):
        from pptx import Presentation
        spec = self.spec()
        block = self.block(spec)
        block['direction'] = 'down'
        self.deepen(block)
        self.assertEqual(self.result(spec)['errors'], [])
        model = self.model(spec)
        self.assertEqual(model['issues'], [])
        routes = {it['id']: it['route'] for it in model['items'] if it['kind'] == 'connector'}
        self.assertEqual(routes['gap__baristas'], 'vhv')
        deck = pptx_renderer.compile_pptx(spec, self.work / 'td.pptx')
        group = next(sh for sl in Presentation(str(deck)).slides for sh in sl.shapes
                     if sh.name == 'pai:diagram' and any(c.name == 'pai:dg_quit' for c in sh.shapes))
        conn = next(c for c in group.shapes if c.name == 'pai:dg_connector_baristas__quit')
        self.assertEqual(conn._element.find('.//{*}xfrm').get('rot'), '5400000')

    def test_structure_additive_and_focal_errors(self):
        spec = self.spec()
        block = self.block(spec)
        block['nodes'][2]['value'] = 7
        block['nodes'][0]['focal'] = True
        block['nodes'].append({'node_id': 'orphan', 'parent': 'nobody', 'label': 'Orphan'})
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('the children add up to 31, not 30', errs)
        self.assertIn('not both', errs)
        self.assertIn('its parent `nobody` is not a node', errs)
        spec = self.spec()
        self.block(spec)['nodes'][1].pop('parent')
        self.assertIn('exactly one root', ' '.join(self.result(spec)['errors']))

    def test_html_and_png(self):
        spec = self.spec()
        out = html_renderer.compile_html(spec, self.work / 't.html').read_text(encoding='utf-8')
        for label in ('Baristas', '22 roles', 'Bakers'):
            self.assertIn(f'>{label}</text>', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'tpng')[-1].exists())


class DotPlots(CoffeeWorkspace, unittest.TestCase):
    """D-056 / PAT-VIS-005: horizontal and connected dot plots, connectors, arrows and lighter gridlines."""
    RUN = ROOT / '50_evals/runs/bench_en_software_1plus4'

    DOT_SLIDE = 4  # slide 5, the dot plot; the gate slide comes after it (D-130)

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def panel(self, spec):
        return spec['appendix_slides'][0]['visual_spec']['panels'][0]

    def chart_xml(self, deck, slide_no):
        from pptx import Presentation
        slide = content_slides(deck)[slide_no]
        return [sh.chart._chartSpace for sh in slide.shapes if getattr(sh, 'has_chart', False) and sh.has_chart]

    def test_benchmark_is_clean_and_checks_fire(self):
        res = self.result(self.spec())
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-056' in w or 'PAT-VIS-005' in w])
        spec = self.spec()
        self.panel(spec)['x_axis']['categories'] = list(reversed(self.panel(spec)['x_axis']['categories']))
        self.assertIn('not in the stated order', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        spec['appendix_slides'][0].pop('progressive_reveal')  # D-059: the reading aid lives in the speaker notes
        self.assertIn('less familiar than bars', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        line = next(p for s in spec['slides'] for p in (s.get('visual_spec') or {}).get('panels', []) if p['chart_family'] == 'line_chart')
        line['series'] = [dict(line['series'][0], visual_role='context_greyscale', series_name=f's{i}') for i in range(6)]
        self.assertIn('lines and none in the focal tier', ' '.join(self.result(spec)['warnings']))

    def test_pptx_horizontal_vertical_and_arrow(self):
        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'h.pptx')
        cs = self.chart_xml(deck, self.DOT_SLIDE)[0]
        self.assertIsNotNone(cs.find('.//{*}scatterChart'))
        err = cs.find('.//{*}errBars')
        self.assertEqual(err.find('{*}errDir').get('val'), 'x')
        from pptx import Presentation
        names = [sh.name for sh in content_slides(deck)[self.DOT_SLIDE].shapes]
        self.assertEqual(names.count('pai:label'), 4)
        self.assertIn('E5E7EB', ''.join(el.get('val', '') for el in self.chart_xml(deck, 0)[0].iter('{*}srgbClr')))  # P10 gridlines
        p = self.panel(spec)
        p['orientation'] = 'vertical'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'v.pptx')
        self.assertIsNotNone(self.chart_xml(deck, self.DOT_SLIDE)[0].find('.//{*}hiLowLines'))
        p['connector'] = 'arrow'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'a.pptx')
        err = self.chart_xml(deck, self.DOT_SLIDE)[0].find('.//{*}errBars')
        self.assertEqual(err.find('.//{*}tailEnd').get('w'), 'lg')
        plus = [float(v.text) for v in err.find('{*}plus').iter('{*}v')]
        gaps = [b['value'] - a['value'] for a, b in zip(p['series'][0]['data_points'], p['series'][1]['data_points'])]
        for length, gap in zip(plus, gaps):
            if gap > 0:
                self.assertLess(length, gap)  # the tip stops at the end dot's edge
        import pptx_qa
        self.assertEqual([i for i in pptx_qa.inspect_pptx_typography(deck, 'live') if 'floor' in i], [])

    def test_html_and_preview(self):
        spec = self.spec()
        out = html_renderer.compile_html(spec, self.work / 'd.html').read_text(encoding='utf-8')
        self.assertIn('class="dot-connector"', out)
        self.panel(spec)['connector'] = 'arrow'
        out = html_renderer.compile_html(spec, self.work / 'a.html').read_text(encoding='utf-8')
        self.assertIn('dot-connector arrow', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'png')[-1].exists())

    def test_vietnamese_single_horizontal(self):
        import pptx_qa
        spec = self.spec()
        spec['deck_meta']['deck_language'] = 'vi'
        p = self.panel(spec)
        p['dot_style'] = 'single'
        p.pop('connector'); p['category_order'] = 'natural'
        p['series'] = p['series'][1:]
        p['x_axis']['categories'] = ['Châu Mỹ', 'Châu Âu', 'Châu Á – Thái Bình Dương', 'Trung Đông và châu Phi']
        for dp, cat in zip(p['series'][0]['data_points'], p['x_axis']['categories']):
            dp['category'] = cat
        deck = pptx_renderer.compile_pptx(spec, self.work / 'vi.pptx')
        self.assertEqual([i for i in pptx_qa.inspect_pptx_typography(deck, 'live', deck_language='vi') if 'floor' in i], [])


class BarForms(CoffeeWorkspace, unittest.TestCase):
    """D-057 / PAT-VIS-004: horizontal, 100 % and diverging stacks, separators, clustered cap and bar order."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def panel(self, spec):
        return spec['appendix_slides'][0]['visual_spec']['panels'][0]

    def chart(self, deck):
        from pptx import Presentation
        slide = content_slides(deck)[-1]
        return next(sh.chart for sh in slide.shapes if getattr(sh, 'has_chart', False) and sh.has_chart), slide

    def test_benchmark_is_clean_and_checks_fire(self):
        res = self.result(self.spec())
        self.assertEqual(res['errors'], [])
        self.assertFalse([w for w in res['warnings'] if 'D-057' in w or 'PAT-VIS-004' in w])
        spec = self.spec()
        p = self.panel(spec)
        p['stack_mode'] = 'percent'
        for ser in p['series']:
            ser.pop('diverging_side')
        p['series'][0]['data_points'][0]['value'] = 40.0
        p['series'][0]['visual_role'] = 'context_greyscale'  # the focal series ('Tốt hơn nhiều') is now last
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('do not sum to 100', warns)
        self.assertIn('is not first, so it has no baseline', warns)
        spec = self.spec()
        p = self.panel(spec)
        p['series'][0]['diverging_side'] = 'positive'
        self.assertIn('from the most negative answer', ' '.join(self.result(spec)['errors']))
        p['series'][0]['diverging_side'] = 'negative'
        p.pop('colour_scale')
        errors = ' '.join(self.result(spec)['errors'])
        self.assertIn('needs `colour_scale: diverging`', errors)
        spec = self.spec()
        bars = spec['slides'][1]['visual_spec']['panels'][0]
        bars['series'] = [dict(bars['series'][0], series_name=f's{i}') for i in range(4)]
        bars['category_order'] = 'by_value'
        bars['x_axis']['categories'] = list(reversed(bars['x_axis']['categories']))
        for ser in bars['series']:
            ser['data_points'] = list(reversed(ser['data_points']))
        res = self.result(spec)
        warns = ' '.join(res['warnings'])
        self.assertIn('4 clustered bar series', warns)
        self.assertIn('not sorted largest first', warns)
        self.assertNotIn('apply only to `dot_plot`', ' '.join(res['errors']))  # B7: category_order is legal on bars
        bars['stack_mode'], bars['category_order'] = 'count', 'by_gap'
        errors = ' '.join(self.result(spec)['errors'])
        self.assertIn('`stack_mode` applies only to `stacked_bar_chart`', errors)
        self.assertIn('`by_gap` is for connected dot plots', errors)

    def test_pptx_diverging_emission_axis_and_separators(self):
        chart, slide = self.chart(pptx_renderer.compile_pptx(self.spec(), self.work / 'd.pptx'))
        cs = chart._chartSpace
        self.assertEqual(cs.find('.//{*}barDir').get('val'), 'bar')
        self.assertEqual(cs.find('.//{*}grouping').get('val'), 'stacked')
        series = list(chart.plots[0].series)[:6]
        self.assertEqual([s.name for s in series], ['Như năm nay', 'Xấu hơn', 'Xấu hơn nhiều', 'Như năm nay', 'Tốt hơn', 'Tốt hơn nhiều'])
        self.assertTrue(all(v < 0 for s in series[:3] for v in s.values))  # neutral half, then outward from zero
        self.assertTrue(all(v > 0 for s in series[3:] for v in s.values))
        self.assertAlmostEqual(-series[0].values[0], series[3].values[0])
        fmt = cs.find('.//{*}valAx/{*}numFmt').get('formatCode')
        self.assertEqual(fmt.split(';')[0], fmt.split(';')[1])  # B3: no minus signs on the axis
        self.assertEqual(cs.find('.//{*}valAx/{*}crosses').get('val'), 'max')
        self.assertEqual(chart.value_axis.minimum_scale, -chart.value_axis.maximum_scale)
        labels = [t.text for t in cs.iter('{*}t')]
        self.assertTrue(labels and not any(t.startswith('-') for t in labels))
        self.assertEqual(sum(t == '31%' for t in labels), 1)  # the split neutral answer is labelled once
        ln = series[1].format.line
        self.assertEqual((str(ln.color.rgb), ln.width.pt), ('FFFFFF', pptx_renderer.SEPARATOR_PT))
        names = [s['series_name'] for s in self.panel(self.spec())['series']]
        self.assertTrue(chart.has_legend)  # D-060: a native legend in answer order; drawn series are hidden from it
        self.assertEqual([s.name for s in chart.plots[0].series][6:], names)
        self.assertEqual(len(cs.findall('.//{*}legendEntry')), 6)
        self.assertEqual(ln.color.rgb, series[5].format.line.color.rgb)
        from color_contrast import inside_label_hex
        self.assertEqual((inside_label_hex('#D95F02'), inside_label_hex('#8C8C8C'), inside_label_hex('#86B0DA')), ('#FFFFFF', '#1F2937', '#1F2937'))

    def test_pptx_horizontal_count_and_percent(self):
        spec = self.spec()
        p = self.panel(spec)
        p['stack_mode'] = 'percent'
        chart, _ = self.chart(pptx_renderer.compile_pptx(spec, self.work / 'p.pptx'))
        cs = chart._chartSpace
        self.assertEqual((cs.find('.//{*}barDir').get('val'), cs.find('.//{*}grouping').get('val')), ('bar', 'percentStacked'))
        self.assertEqual((chart.value_axis.minimum_scale, chart.value_axis.maximum_scale), (0, 1))
        self.assertEqual(cs.find('.//{*}valAx/{*}numFmt').get('formatCode'), '0%')
        self.assertEqual([s.name for s in chart.plots[0].series], [s['series_name'] for s in p['series']])  # spec order
        p['stack_mode'], p['orientation'] = 'count', 'vertical'
        chart, _ = self.chart(pptx_renderer.compile_pptx(spec, self.work / 'c.pptx'))
        cs = chart._chartSpace
        self.assertEqual((cs.find('.//{*}barDir').get('val'), cs.find('.//{*}grouping').get('val')), ('col', 'stacked'))

    def test_html_and_preview_agree(self):
        spec = self.spec()
        out = html_renderer.compile_html(spec, self.work / 'd.html').read_text(encoding='utf-8')
        svg = out[out.index('data-panel-id="panel_outlook"'):]
        svg = svg[:svg.index('</svg>')]
        self.assertEqual(svg.count('class="stack-segment'), 3 * 5)  # three rows, neutral drawn as one bar (D-151)
        self.assertEqual(svg.count('class="stack-legend"'), 5)
        self.assertNotIn('>-', svg)
        self.assertIn(f'stroke-width="{pptx_renderer.SEPARATOR_PT:.2f}"'[:-6], svg)
        model = html_renderer.stack_model(self.panel(spec))
        self.assertEqual(model['axis'], (-80.0, 80.0, 40.0))
        self.assertEqual([lbl[2] for lbl in model['rows'][0]['labels'] if abs(lbl[0]) < 1e-9], ['31%'])  # neutral centred on zero
        self.panel(spec)['orientation'] = 'vertical'
        out = html_renderer.compile_html(spec, self.work / 'v.html').read_text(encoding='utf-8')
        self.assertIn('class="stack-segment', out)
        self.assertTrue(html_renderer.export_slide_pngs(spec, self.work / 'png')[-1].exists())

    def test_vietnamese_labels_meet_floors(self):
        import pptx_qa
        deck = pptx_renderer.compile_pptx(self.spec(), self.work / 'vi.pptx')
        self.assertEqual([i for i in pptx_qa.inspect_pptx_typography(deck, 'live', deck_language='vi') if 'floor' in i], [])


class NoDefensiveCaveats(CoffeeWorkspace, unittest.TestCase):
    """D-058: cards carry insights, never method caveats; no slide text tells the audience how to read it."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def errors(self, spec):
        return ' '.join(validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors'])

    def test_caveat_cards_and_reader_instructions_fail(self):
        self.assertNotIn('D-058', self.errors(self.spec()))
        for text in ('Nhóm trên 50 thành viên chỉ có 18 hợp tác xã trả lời.', 'Mức 27,8% chưa đủ chắc để so sánh.',
                     'Only 18 respondents in this group.', 'Interpret the 27.8% with caution.'):
            spec = self.spec()
            spec['slides'][2]['word_jobs']['annotations'] = [{'text': text, 'target_panel_id': 'panel_size', 'anchor_data_point': '-', 'color_tie_spans': []}]
            self.assertIn('defensive method caveat', self.errors(spec), text)
        for loc, text in (('reading_note', 'Biểu đồ này cần đọc theo hàng ngang.'), ('chart_title', 'Revenue (should be read as an index)')):
            spec = self.spec()
            spec['slides'][2]['word_jobs'][loc] = text
            self.assertIn('tells the audience how to read', self.errors(spec), text)
        spec = self.spec()
        spec['slides'][4]['word_jobs']['implementation_steps'][2]['title'] = 'Kế hoạch thận trọng'
        self.assertNotIn('D-058', self.errors(spec))  # an insight about caution is not a caveat

    def test_d059_repeat_cards_and_reading_guidance_warn(self):
        warns = lambda spec: ' '.join(validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'])  # noqa: E731
        self.assertNotIn('D-059', warns(self.spec()))
        spec = self.spec()
        wj = spec['slides'][2]['word_jobs']
        wj['recommendation_callout']['text'] = 'Hợp tác xã nhỏ báo giảm doanh thu nhiều hơn nhóm lớn.'
        self.assertIn('mostly restates the title', warns(spec))
        spec = self.spec()
        spec['slides'][2]['word_jobs']['reading_note'] = 'Mỗi thanh là một nhóm quy mô.'
        self.assertIn('explains how to read the chart', warns(spec))


class KeySlides(CoffeeWorkspace, unittest.TestCase):
    """D-063: dark key slides (non-chart only, capped) and the section divider in contract, validator and renderers."""
    RUN = ROOT / '50_evals/runs/bench_vi_bep_giao_do_an'

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def with_divider(self, spec):
        closing = spec['slides'][-1]
        div = {k: v for k, v in closing.items() if k != 'progressive_reveal'}
        div = yaml.safe_load(yaml.safe_dump(div))
        div['slide_id'] = 'divider_02'
        div['layout_spec'].update(layout_type='section_divider', section_number=2)
        wj = div['word_jobs']
        wj['takeaway_title'].update(text='Đơn trễ dồn vào hai khung giờ cao điểm.', color_tie_spans=[])
        wj['section_question'] = 'Đơn trễ tập trung vào lúc nào, và bếp thiếu gì ở những giờ đó?'
        for k in ('recommendation_callout', 'implementation_steps', 'annotations', 'chart_title'):
            wj.pop(k, None)
        spec['slides'].insert(1, div)
        return spec

    def test_closing_decision_slide_is_key_by_default(self):
        spec = self.spec()
        self.assertEqual(pptx_renderer.key_slide_ids(spec), {spec['slides'][-1]['slide_id']})
        spec['slides'][-1]['layout_spec']['emphasis'] = 'standard'
        self.assertEqual(pptx_renderer.key_slide_ids(spec), set())
        dark = pptx_renderer.key_slide_palette(spec['deck_meta'])
        for role in ('focal', 'text_primary', 'text_muted'):
            self.assertGreaterEqual(validate_spec.contrast_ratio(dark[role], dark['background']), 4.5, role)

    def test_validator_rules(self):
        self.assertFalse([e for e in self.result(self.spec())['errors'] if 'D-063' in e])
        spec = self.spec()
        spec['slides'][0]['layout_spec']['emphasis'] = 'key'
        self.assertIn('only non-chart slides can be key slides', ' '.join(self.result(spec)['errors']))
        spec = self.with_divider(self.spec())
        res = self.result(spec)
        self.assertFalse([e for e in res['errors'] if 'D-063' in e])
        self.assertIn('dividers pay off from', ' '.join(res['warnings']))
        div = spec['slides'][1]
        div['layout_spec'].pop('section_number')
        div['word_jobs']['section_question'] = ''
        div['word_jobs']['recommendation_callout'] = {'text': 'Duyệt ngay.'}
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('needs `layout_spec.section_number`', 'needs `word_jobs.section_question`', 'remove recommendation_callout'):
            self.assertIn(msg, errs)
        spec = self.spec()
        spec['slides'][-2].setdefault('layout_spec', {})
        spec['slides'][-2]['layout_spec'].update(layout_type='statement_or_transition', emphasis='key')
        spec['slides'][-2].pop('visual_spec', None)
        res = self.result(spec)
        self.assertIn('needs `emphasis_reason`', ' '.join(res['errors']))
        self.assertIn('two key slides in a row', ' '.join(res['warnings']))

    def test_renderers_draw_key_slides_and_dividers(self):
        from pptx import Presentation
        import html_renderer
        import pptx_qa
        spec = self.with_divider(self.spec())
        dark = pptx_renderer.key_slide_palette(spec['deck_meta'])
        deck = pptx_renderer.compile_pptx(spec, self.work / 'k.pptx')
        slides = content_slides(deck)
        div, closing = slides[1], slides[len(spec['slides']) - 1]
        for s in (div, closing):
            self.assertEqual(str(s.background.fill.fore_color.rgb), dark['background'].lstrip('#'))
        self.assertNotEqual(slides[0].background.fill.type, MSO_FILL.SOLID)
        names = {sh.name for sh in div.shapes}
        self.assertTrue({'pai:section_number', 'pai:section_question'} <= names)
        self.assertEqual(div.shapes.title.text_frame.text.replace('\xa0', ' '), 'Đơn trễ dồn vào hai khung giờ cao điểm.')
        tie = [r for r in closing.shapes.title.text_frame.paragraphs[0].runs if r.font.color and r.font.color.type is not None]
        self.assertIn(dark['focal'].lstrip('#'), {str(r.font.color.rgb) for r in tie})
        self.assertEqual(pptx_qa.inspect_pptx_typography(deck, 'live', deck_language='vi'), [])
        page = html_renderer.compile_html(spec, self.work / 'k.html').read_text(encoding='utf-8')
        self.assertIn('class="slide divider key', page)
        self.assertIn('class="section-number">02<', page)
        pngs = html_renderer.export_slide_pngs(spec, self.work / 'png')
        self.assertEqual(len(pngs), len(spec['slides']) + len(spec.get('appendix_slides') or []))


class TilesImageSpotlight(CoffeeWorkspace, unittest.TestCase):
    """D-064: two-thirds card grid, side image slot, big-number tiles and the spotlight slide."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def tile_slide(self, spec):
        return next(s for s in spec['slides'] if (s.get('word_jobs') or {}).get('step_style') == 'big_number')

    def test_tile_rules(self):
        self.assertFalse([e for e in self.result(self.spec())['errors'] if 'D-064' in e])
        spec = self.spec()
        steps = self.tile_slide(spec)['word_jobs']['implementation_steps']
        steps.append(dict(steps[1]))
        steps[1]['focal'] = True
        steps[2]['title'] = '18,3% trong số'
        steps[0]['source_cell_ref'] = 'difficulties.csv!R3C2'
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('one to 3 numbers', 'at most one tile is `focal`', 'a tile shows one number', 'does not match source'):
            self.assertIn(msg, errs)
        spec = self.spec()
        self.tile_slide(spec)['word_jobs']['implementation_steps'][1].pop('source_cell_ref')
        self.assertIn('needs `source_cell_ref`', ' '.join(self.result(spec)['errors']))

    def test_side_image_and_spotlight_rules(self):
        from PIL import Image
        Image.new('RGB', (40, 30), '#888888').save(self.work / 'inputs/kitchen.png')
        spec = self.spec()
        slide = self.tile_slide(spec)
        slide['word_jobs']['side_image'] = {'path': 'kitchen.png', 'alt_text': 'Bếp trung tâm', 'referenced_in': 'speaker_notes'}
        res = self.result(spec)
        self.assertFalse([e for e in res['errors'] if 'D-064' in e])
        self.assertIn('referenced in the speaker notes, but the slide has none', ' '.join(res['warnings']))
        slide['word_jobs']['side_image'] = {'path': 'missing.png', 'alt_text': '', 'referenced_in': 'slide_text'}
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('was not found in inputs/', errs)
        self.assertIn('`alt_text` is required', errs)
        spec = self.spec()
        self.tile_slide(spec)['layout_spec']['emphasis'] = 'spotlight'
        self.assertFalse([e for e in self.result(spec)['errors'] if 'D-064' in e])
        spec['slides'][0]['layout_spec']['emphasis'] = 'spotlight'
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('only for big-number tile slides', errs)
        self.assertIn('keep one per deck', errs)
        self.assertGreaterEqual(validate_spec.contrast_ratio('#FFFFFF', pptx_renderer.spotlight_palette({'theme_palette': {'two_tier_accent': {'primary_focal_hex': '#D95F02', 'shaded_delta_fill_hex': '#FEE6CE'}}})['background']), 4.5)

    def test_renderers_draw_grid_tiles_image_and_spotlight(self):
        from PIL import Image
        from pptx import Presentation
        from pptx.util import Emu
        import html_renderer
        Image.new('RGB', (40, 30), '#888888').save(self.work / 'inputs/kitchen.png')
        spec = self.spec()
        slide_spec = self.tile_slide(spec)
        idx = spec['slides'].index(slide_spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/t.pptx')
        slide = content_slides(deck)[idx]
        hero = next(sh for sh in slide.shapes if sh.name == 'pai:statement_hero')
        tiles = [sh for sh in slide.shapes if sh.name == 'pai:step']
        self.assertEqual(len(tiles), 3)
        self.assertEqual(hero.left + hero.width, tiles[1].left + tiles[1].width)  # D-064: the card ends on a grid line
        numbers = [t.text_frame.paragraphs[0] for t in tiles]
        self.assertEqual(numbers[0].font.size.pt, pptx_renderer.TYPE_SCALES['live']['tile_number'])
        focal = spec['deck_meta']['theme_palette']['two_tier_accent']['primary_focal_hex'].lstrip('#')
        self.assertEqual(str(numbers[0].font.color.rgb), focal)
        self.assertNotEqual(str(numbers[1].font.color.rgb), focal)
        # one tile sits beside the card; the side image takes that column on a card slide
        one = yaml.safe_load(yaml.safe_dump(spec))
        self.tile_slide(one)['word_jobs']['implementation_steps'] = self.tile_slide(one)['word_jobs']['implementation_steps'][:1]
        s1 = content_slides(pptx_renderer.compile_pptx(one, self.work / 'output/one.pptx'))[idx]
        h1 = next(sh for sh in s1.shapes if sh.name == 'pai:statement_hero')
        t1 = next(sh for sh in s1.shapes if sh.name == 'pai:step')
        self.assertEqual((t1.top, t1.height), (h1.top, h1.height))
        img = yaml.safe_load(yaml.safe_dump(spec))
        wj = self.tile_slide(img)['word_jobs']
        wj.pop('step_style')
        wj['side_image'] = {'path': 'kitchen.png', 'alt_text': 'Bếp trung tâm', 'referenced_in': 'slide_text'}
        s2 = content_slides(pptx_renderer.compile_pptx(img, self.work / 'output/img.pptx'))[idx]
        pic = next(sh for sh in s2.shapes if sh.name == 'pai:side_image')
        self.assertEqual(pic._element.find('.//{*}cNvPr').get('descr'), 'Bếp trung tâm')
        # spotlight: focal-colour background, white text, cards without fill
        spot = yaml.safe_load(yaml.safe_dump(spec))
        self.tile_slide(spot)['layout_spec']['emphasis'] = 'spotlight'
        s3 = content_slides(pptx_renderer.compile_pptx(spot, self.work / 'output/spot.pptx'))[idx]
        self.assertEqual(str(s3.background.fill.fore_color.rgb), pptx_renderer.spotlight_palette(spot['deck_meta'])['background'].lstrip('#'))
        colours = [str(f.color.rgb) for sh in s3.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for f in [p.font] + [r.font for r in p.runs] if f.color and f.color.type is not None]
        self.assertTrue(colours and set(colours) == {'FFFFFF'}, set(colours))
        self.assertTrue(all(sh.fill.type != MSO_FILL.SOLID for sh in s3.shapes if sh.name in ('pai:step', 'pai:statement_hero')))
        page = html_renderer.compile_html(spot, self.work / 'output/spot.html').read_text(encoding='utf-8')
        self.assertIn('class="tile-number focal"', page)
        self.assertIn(' spotlight', page)
        self.assertIn('grid-template-columns: repeat(3, 1fr)', page)
        page = html_renderer.compile_html(img, self.work / 'output/img.html').read_text(encoding='utf-8')
        self.assertIn('class="side-image"', page)
        self.assertEqual(len(html_renderer.export_slide_pngs(spot, self.work / 'png')), len(spec['slides']) + len(spec.get('appendix_slides') or []))


class ImageEvidence(CoffeeWorkspace, unittest.TestCase):
    """D-105: the image_evidence layout in the contract, validator and three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def image_slide(self, spec, size=(1800, 1100)):
        from PIL import Image
        Image.new('RGB', size, '#888888').save(self.work / 'inputs/tracker.png')
        slide = next(s for s in spec['slides'] if (s.get('layout_spec') or {}).get('layout_type') == 'one_sided_right_text')
        slide.pop('visual_spec')
        slide['layout_spec']['layout_type'] = 'image_evidence'
        slide['image_spec'] = {'path': 'tracker.png', 'alt_text': 'Applicant tracker queue', 'referenced_in': 'slide_text', 'panel_title': 'Applicant tracker'}
        return slide

    def d105(self, res, key='errors'):
        return [m for m in res[key] if 'D-105' in m]

    def test_valid_slide_and_errors(self):
        spec = self.spec()
        self.image_slide(spec)
        res = self.result(spec)
        self.assertEqual(self.d105(res), [])
        self.assertEqual(self.d105(res, 'warnings'), [])
        spec = self.spec()
        slide = self.image_slide(spec)
        slide['image_spec'].update({'path': 'missing.gif', 'alt_text': ' ', 'panel_title': ''})
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('was not found in inputs/', '`alt_text` is required', '`panel_title` is required', 'is not a PNG or JPEG'):
            self.assertIn(msg, errs)
        spec = self.spec()
        slide = self.image_slide(spec)
        spec['slides'][-1]['image_spec'] = slide.pop('image_spec')
        slide['visual_spec'] = {'render_mode': 'native_editable_chart', 'panels': []}
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('requires `image_spec`', errs)
        self.assertIn('carries `image_spec`, not `visual_spec`', errs)
        self.assertIn('`image_spec` belongs only on `image_evidence` slides', errs)

    def test_low_resolution_and_missing_cards_warn(self):
        spec = self.spec()
        slide = self.image_slide(spec, size=(600, 400))
        slide['word_jobs'].pop('annotations', None)
        slide['word_jobs'].pop('recommendation_callout', None)
        slide['image_spec']['referenced_in'] = 'speaker_notes'
        slide.pop('progressive_reveal', None)
        warns = ' '.join(self.d105(self.result(spec), 'warnings'))
        self.assertIn('dpi at its placed width', warns)
        self.assertIn('no finding or callout beside the image', warns)
        self.assertIn('referenced in the speaker notes, but the slide has none', warns)

    def test_renderers_draw_the_image(self):
        from pptx.util import Emu
        spec = self.spec()
        slide_spec = self.image_slide(spec)
        slide_spec['image_spec']['credit'] = 'Screenshot: Copperleaf HR.'
        idx = spec['slides'].index(slide_spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/img.pptx')
        slide = content_slides(deck)[idx]
        pic = next(sh for sh in slide.shapes if sh.name == 'pai:image_evidence')
        self.assertEqual(pic._element.find('.//{*}cNvPr').get('descr'), 'Applicant tracker queue')
        self.assertAlmostEqual(Emu(pic.left).inches, 0.60, places=2)  # top-left of the chart area
        self.assertAlmostEqual(pic.width / pic.height, 1800 / 1100, places=2)  # fitted, not cropped
        self.assertEqual(pic.line.width.pt, 0.75)
        side = [sh for sh in slide.shapes if sh.left >= pic.left + pic.width and sh.has_text_frame and sh.name != 'pai:footer']
        self.assertTrue(side)
        self.assertFalse([sh for sh in slide.shapes if getattr(sh, 'has_chart', False) and sh.has_chart])
        source = next(sh for sh in slide.shapes if sh.name == 'pai:source_footnote').text_frame.text
        self.assertTrue(source.endswith('Screenshot: Copperleaf HR.'), source)
        page = html_renderer.compile_html(spec, self.work / 'output/img.html').read_text(encoding='utf-8')
        self.assertIn('class="evidence-image"', page)
        self.assertIn('layout-image_evidence', page)
        pngs = html_renderer.export_slide_pngs(spec, self.work / 'png')
        self.assertEqual(len(pngs), len(spec['slides']) + len(spec.get('appendix_slides') or []))


class ImageGrid(CoffeeWorkspace, unittest.TestCase):
    """D-105: the image_grid layout in the contract, validator and three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def grid_slide(self, spec, n=3, size=(1600, 1000)):
        from PIL import Image
        slide = next(s for s in spec['slides'] if (s.get('layout_spec') or {}).get('layout_type') == 'one_sided_right_text')
        slide.pop('visual_spec')
        slide['layout_spec']['layout_type'] = 'image_grid'
        names = ['Mint Chill Cold Brew', 'Hazelnut Cloud Mocha', 'Espresso Tonic', 'Maple Oat Latte']
        slide['image_panels'] = []
        for i in range(n):
            Image.new('RGB', size, '#888888').save(self.work / f'inputs/drink{i}.png')
            slide['image_panels'].append({'path': f'drink{i}.png', 'alt_text': names[i], 'panel_title': names[i], 'caption': 'Sold in every store'})
        slide['image_panels'][0]['focal'] = True
        return slide

    def d105(self, res, key='errors'):
        return [m for m in res[key] if 'D-105' in m]

    def test_valid_grid_and_errors(self):
        spec = self.spec()
        self.grid_slide(spec)
        res = self.result(spec)
        self.assertEqual(self.d105(res), [])
        self.assertEqual(self.d105(res, 'warnings'), [])
        spec = self.spec()
        slide = self.grid_slide(spec, n=4)
        slide['image_panels'][1].update({'focal': True, 'path': 'nope.gif', 'caption': 'Fell 14% in the year, far more than every other drink on the menu'})
        slide['image_panels'][2]['panel_title'] = ''
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('at most one image panel is `focal`', 'is not a PNG or JPEG', 'was not found in inputs/', '`panel_title` is required', 'the caption must stay short', "shows '14%'; add `source_cell_ref`"):
            self.assertIn(msg, errs)
        spec = self.spec()
        slide = self.grid_slide(spec)
        spec['slides'][-1]['image_panels'] = slide.pop('image_panels')
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('shows 2-4 images (found 0)', errs)
        self.assertIn('`image_panels` belong only on `image_grid` slides', errs)

    def test_shape_and_resolution_warnings(self):
        from PIL import Image
        spec = self.spec()
        slide = self.grid_slide(spec, size=(500, 400))
        Image.new('RGB', (1600, 600), '#888888').save(self.work / 'inputs/drink2.png')
        for p in slide['image_panels']:
            p.pop('focal', None)
        slide['word_jobs']['takeaway_title']['color_tie_spans'] = [{'substring': slide['word_jobs']['takeaway_title']['text'].split()[0], 'color_hex': '#D95F02', 'linked_series_or_category': 'focal series'}]
        warns = ' '.join(self.d105(self.result(spec), 'warnings'))
        self.assertIn('dpi at its placed width', warns)
        self.assertIn('differ in shape by more than 15 %', warns)
        self.assertIn('no image panel is `focal`', warns)

    def test_renderers_draw_the_grid(self):
        from pptx.util import Emu
        for n in (3, 4):
            spec = self.spec()
            slide_spec = self.grid_slide(spec, n=n)
            idx = spec['slides'].index(slide_spec)
            slide = content_slides(pptx_renderer.compile_pptx(spec, self.work / f'output/grid{n}.pptx'))[idx]
            pics = [sh for sh in slide.shapes if sh.name == 'pai:image_evidence']
            self.assertEqual(len(pics), n)
            self.assertEqual(len({(p.width, p.height) for p in pics}), 1)  # equal panels
            self.assertAlmostEqual(Emu(pics[0].left).inches, 0.60, places=2)
            caps = [sh for sh in slide.shapes if sh.name == 'pai:image_caption']
            self.assertEqual(len({c.top for c in caps}), 2 if n == 4 else 1)  # one caption line per row
            focal = pptx_renderer.readable_text_hex(spec['deck_meta']['theme_palette']['two_tier_accent']['primary_focal_hex'], '#FFFFFF', 4.5).lstrip('#')
            self.assertEqual(str(caps[0].text_frame.paragraphs[0].font.color.rgb), focal)
            self.assertNotEqual(str(caps[1].text_frame.paragraphs[0].font.color.rgb), focal)
            cards = [sh for sh in slide.shapes if sh.has_text_frame and sh.name not in ('pai:image_caption', 'pai:panel_title') and sh.top > pics[0].top and sh.top < Emu(int(6.8 * 914400))]
            if n == 4:  # cards beside the 2 x 2 grid
                self.assertTrue(all(c.left >= pics[1].left + pics[1].width for c in cards), [c.name for c in cards])
            else:  # cards in the bottom strip
                self.assertTrue(all(c.top >= caps[0].top + caps[0].height for c in cards), [c.name for c in cards])
            page = html_renderer.compile_html(spec, self.work / f'output/grid{n}.html').read_text(encoding='utf-8')
            self.assertEqual(page.count('class="evidence-image"'), n)
            self.assertIn('class="image-caption focal"', page)
        self.assertEqual(len(html_renderer.export_slide_pngs(spec, self.work / 'png')), len(spec['slides']) + len(spec.get('appendix_slides') or []))



class QuoteEvidence(CoffeeWorkspace, unittest.TestCase):
    """D-105 / D-108: the quote_evidence layout in the contract, validator and three renderers."""

    COMMENTS = [
        'I passed the interview, then heard nothing about a trial shift for over a week. By then I had taken another job.',
        'The hourly rate in the offer was lower than the café across the street pays.',
        'They could only offer early mornings, and I have classes until ten.',
    ]

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def quote_slide(self, spec, n=3):
        import csv
        with (self.work / 'inputs/quotes.csv').open('w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['id', 'store', 'comment'])
            for i, c in enumerate(self.COMMENTS):
                w.writerow([f'W{i}', 'Harbor Street', c])
        with (self.work / 'inputs/reasons.csv').open('w', encoding='utf-8', newline='') as fh:
            fh.write('reason,applicants\nWaited,14\nPay,9\nHours,7\n')
        slide = next(s for s in spec['slides'] if (s.get('layout_spec') or {}).get('layout_type') == 'one_sided_right_text')
        slide.pop('visual_spec')
        slide['layout_spec']['layout_type'] = 'quote_evidence'
        texts = ['I passed the interview, then heard nothing about a trial shift for over a week… I had taken another job.', self.COMMENTS[1], self.COMMENTS[2]]
        slide['quotes'] = [
            {'text': texts[i], 'speaker': 'Barista applicant, Harbor Street', 'source_ref': f'quotes.csv!R{i + 2}C3',
             'group_label': f'Reason {i + 1}: {(14, 9, 7)[i]} applicants', 'count_ref': f'reasons.csv!R{i + 2}C2'}
            for i in range(n)
        ]
        slide['quotes'][0]['focal'] = True
        return slide

    def d108(self, res, key='errors'):
        return [m for m in res[key] if 'D-108' in m or 'D-105' in m]

    def test_valid_quotes_and_errors(self):
        for n in (1, 3):
            spec = self.spec()
            self.quote_slide(spec, n=n)
            res = self.result(spec)
            self.assertEqual(self.d108(res), [])
            self.assertEqual(self.d108(res, 'warnings'), [])
        spec = self.spec()
        slide = self.quote_slide(spec)
        slide['quotes'][1].update({'focal': True, 'text': 'The hourly rate was lower than the café across the street.'})
        slide['quotes'][2].update({'speaker': '', 'count_ref': 'reasons.csv!R2C2'})
        slide['quotes'][0]['count_ref'] = ''
        slide['quotes'][0]['color_tie_spans'] = [{'substring': 'trial shift', 'color_hex': '#D95F02', 'linked_series_or_category': 'focal'}]
        slide['quotes'][1]['color_tie_spans'] = [{'substring': 'no such words', 'color_hex': '#D95F02', 'linked_series_or_category': 'focal'}]
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('at most one quote is `focal`', 'is not verbatim', '`speaker` is required', "shows '1', '14'; add `count_ref`",
                    'at most one Color Tie span across the quotes', 'is not an exact substring of the quote', 'does not match source'):
            self.assertIn(msg, errs)
        spec = self.spec()
        slide = self.quote_slide(spec)
        slide['quotes'][1]['text'] = ' '.join(['word'] * 21)
        slide['quotes'][2]['source_ref'] = 'quotes.csv!R2C3:R3C3'
        spec['slides'][-1]['quotes'] = [dict(slide['quotes'][0])]
        errs = ' '.join(self.result(spec)['errors'])
        self.assertIn('the quote must stay short (<= 20 words', errs)
        self.assertIn('a quote cites one CSV cell', errs)
        self.assertIn('`quotes` belong only on `quote_evidence` slides', errs)
        spec = self.spec()
        slide = self.quote_slide(spec)
        slide['quotes'] = slide['quotes'] * 2
        self.assertIn('shows 1-3 quotes (found 6)', ' '.join(self.result(spec)['errors']))

    def test_warnings(self):
        spec = self.spec()
        slide = self.quote_slide(spec)
        slide['quotes'][0].pop('focal')
        slide['quotes'][1]['speaker'] = 'Maria Lopez, Union Square'
        slide['quotes'][2]['text'] = '"' + slide['quotes'][2]['text'] + '"'
        slide['word_jobs']['takeaway_title']['color_tie_spans'] = [{'substring': slide['word_jobs']['takeaway_title']['text'].split()[0], 'color_hex': '#D95F02', 'linked_series_or_category': 'focal series'}]
        warns = ' '.join(self.d108(self.result(spec), 'warnings'))
        self.assertIn('looks like a personal name', warns)
        self.assertIn('drop the quotation marks', warns)
        self.assertIn('no quote is `focal`', warns)
        self.assertTrue(validate_spec.quote_is_verbatim('the trainer came… five days later', 'The trainer came only five days later.'))
        self.assertFalse(validate_spec.quote_is_verbatim('five days later… the trainer came', 'The trainer came only five days later.'))

    def test_renderers_draw_the_quotes(self):
        from pptx.util import Emu
        for n in (1, 3):
            spec = self.spec()
            slide_spec = self.quote_slide(spec, n=n)
            idx = spec['slides'].index(slide_spec)
            slide = content_slides(pptx_renderer.compile_pptx(spec, self.work / f'output/quotes{n}.pptx'))[idx]
            boxes = [sh for sh in slide.shapes if sh.name == 'pai:quote_text']
            self.assertEqual(len(boxes), n)
            self.assertAlmostEqual(Emu(boxes[0].left).inches, 0.65, places=2)
            first = boxes[0].text_frame.paragraphs[0].text
            self.assertTrue(first.startswith('\u201c') and first.endswith('\u201d'), first)
            self.assertEqual(boxes[0].text_frame.paragraphs[1].text, 'Barista applicant, Harbor Street')
            rules = [sh for sh in slide.shapes if sh.name == 'pai:quote_rule']
            self.assertEqual(len(rules), n)
            self.assertEqual(rules[0].line.width, pptx_renderer.Pt(1.5))
            cards = [sh for sh in slide.shapes if sh.has_text_frame and not sh.name.startswith('pai:quote') and sh.top > boxes[0].top and sh.top < Emu(int(6.8 * 914400))]
            if n == 1:  # cards beside the quote
                self.assertTrue(cards and all(c.left >= boxes[0].left + boxes[0].width for c in cards), [c.name for c in cards])
            else:  # cards in the bottom strip, columns of equal width
                self.assertEqual(len({b.width for b in boxes}), 1)
                self.assertTrue(cards and all(c.top >= boxes[0].top + boxes[0].height for c in cards), [c.name for c in cards])
            page = html_renderer.compile_html(spec, self.work / f'output/quotes{n}.html').read_text(encoding='utf-8')
            self.assertEqual(page.count('<blockquote class="quote-text">'), n)
            self.assertIn('class="quote-rule focal"', page)
            self.assertEqual(len(html_renderer.export_slide_pngs(spec, self.work / f'png{n}')), len(spec['slides']) + len(spec.get('appendix_slides') or []))

class ScatterPlots(CoffeeWorkspace, unittest.TestCase):
    """D-065 / PAT-VIS-010: scatter contract, validator rules and the three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def scatter(self, spec):
        slide = next(s for s in spec.get('appendix_slides') or [] if (s.get('visual_spec') or {}).get('panels', [{}])[0].get('chart_family') == 'scatter_plot')
        return slide, slide['visual_spec']['panels'][0]

    def test_validator_rules(self):
        self.assertFalse([e for e in self.result(self.spec())['errors'] if 'D-065' in e])
        spec = self.spec()
        slide, panel = self.scatter(spec)
        dp = panel['series'][0]['data_points'][0]
        dp.pop('x_source_cell_ref')
        panel['series'][1]['data_points'][0]['x_value'] = 9.5
        panel['trend_line'] = 'linear'
        panel['reference_lines'] = [{'axis': 'x', 'value': 5}, {'axis': 'x', 'value': 6}]
        panel['section_labels'][0]['text'] = 'Stores with waits over five minutes'
        panel['y_axis']['min'], panel['y_axis']['max'] = -5, 5
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('`x_source_cell_ref` is missing', 'lies outside the axes', 'needs `trend_reason`', 'one reference line per axis',
                    'must be at most 4 words', 'tick labels would print rounded'):
            self.assertIn(msg, errs)
        spec = self.spec()
        slide, panel = self.scatter(spec)
        panel['series'][1]['data_points'][1]['x_value'] = 6.4
        self.assertIn('does not match source', ' '.join(self.result(spec)['errors']))
        spec = self.spec()
        slide, _ = self.scatter(spec)
        slide['word_jobs']['takeaway_title']['text'] = 'Long waits cause the three stores to lose sales.'
        self.assertIn('reads as causal on a scatter plot', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        spec['slides'][0]['visual_spec']['panels'][0]['trend_line'] = 'linear'
        self.assertIn('apply only to `scatter_plot`', ' '.join(self.result(spec)['errors']))

    def test_renderers(self):
        from pptx import Presentation
        import html_renderer
        spec = self.spec()
        slide_spec, panel = self.scatter(spec)
        idx = len(spec['slides']) + (spec.get('appendix_slides') or []).index(slide_spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/s.pptx')
        slide = content_slides(deck)[idx]
        chart = next(sh.chart for sh in slide.shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        self.assertEqual(str(chart.chart_type), 'XY_SCATTER (-4169)')
        series = list(chart.plots[0].series)
        self.assertEqual(len(series), 3)  # two groups and the reference line
        focal = series[1]
        self.assertEqual([p.data_label.text_frame.text for p in focal.points], ['Harbor Street', 'Union Square', 'Riverside'])
        self.assertFalse(series[0].points[0].data_label.has_text_frame)  # 2A: context points stay unlabelled
        labels = [sh for sh in slide.shapes if sh.name == 'pai:label']
        self.assertEqual(len(labels), 2)
        accent = spec['deck_meta']['theme_palette']['two_tier_accent']['primary_focal_hex'].lstrip('#')
        over = next(l for l in labels if 'over' in l.text_frame.text)
        self.assertEqual(str(over.text_frame.paragraphs[0].font.color.rgb), accent)
        panel['trend_line'], panel['trend_reason'] = 'linear', 'The audience asked whether the pattern holds across all eight stores.'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/t.pptx')
        chart = next(sh.chart for sh in content_slides(deck)[idx].shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        self.assertEqual(len(chart._chartSpace.xpath('.//c:trendline')), 1)
        page = html_renderer.compile_html(spec, self.work / 'output/s.html').read_text(encoding='utf-8')
        self.assertIn('stroke-dasharray="6 4"', page)
        self.assertIn('Waits over 5 min', page)
        self.assertEqual(len(html_renderer.export_slide_pngs(spec, self.work / 'png')), len(spec['slides']) + len(spec['appendix_slides']))


class StripPlots(CoffeeWorkspace, unittest.TestCase):
    """D-086 / PAT-VIS-013: strip plot contract, validator rules, packing model and the three renderers."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def strip(self, spec):
        slide = next(s for s in spec.get('appendix_slides') or [] if (s.get('visual_spec') or {}).get('panels', [{}])[0].get('chart_family') == 'strip_plot')
        return slide, slide['visual_spec']['panels'][0]

    def test_validator_rules(self):
        res = self.result(self.spec())
        self.assertFalse([m for m in res['errors'] + res['warnings'] if 'D-086' in m])
        spec = self.spec()
        slide, panel = self.strip(spec)
        focal = panel['series'][1]
        focal['data_points'] = focal['data_points'][:2]
        panel['series'][0]['data_points'][0]['value'] = 13.0
        panel['highlight_band_label'] = 'The slowest fifth of stores'
        errs = ' '.join(self.result(spec)['errors'])
        for msg in ('exactly one dot in every row', 'lies outside the axis', 'at most 3 words'):
            self.assertIn(msg, errs)
        spec = self.spec()
        slide, panel = self.strip(spec)
        slide['word_jobs']['takeaway_title']['text'] = 'Harbor Street has longer waits than most stores.'
        panel['series'][0]['data_points'] = [dp for dp in panel['series'][0]['data_points'] if dp['category'] != 'Evening'][:-40] + \
            [dp for dp in panel['series'][0]['data_points'] if dp['category'] == 'Evening']
        warns = ' '.join(self.result(spec)['warnings'])
        self.assertIn('the title names no fifth', warns)
        self.assertIn('items; with fewer than 15', warns)
        spec = self.spec()
        spec['slides'][0]['visual_spec']['panels'][0]['highlight_band'] = 'top_fifth'
        self.assertIn('apply only to `strip_plot`', ' '.join(self.result(spec)['errors']))

    def test_model(self):
        _, panel = self.strip(self.spec())
        model = pptx_renderer.strip_model(panel, 6.0, 4.5, 0.0, 12.0)
        self.assertEqual([r['row'] for r in model['rows']], ['Morning rush', 'Midday', 'Evening'])
        for r in model['rows']:
            focal = [d for d in r['dots'] if d['focal']]
            self.assertEqual(len(focal), 1)
            self.assertEqual(focal[0]['offset'], 0.0)  # the focal dot sits on the row's centre line
            self.assertEqual(len(r['dots']), 48)
            self.assertLessEqual(r['focal'][0]['rank'], 9)  # the title: inside the slowest fifth of 48
            b0, b1 = r['band']
            self.assertTrue(b0 <= r['focal'][0]['value'] <= b1)
            # no two context dots overlap
            dx = pptx_renderer.STRIP_CONTEXT_PT / 72.0 / 6.0 * 12.0
            dy = pptx_renderer.STRIP_CONTEXT_PT / 72.0 / 1.5
            pts = [(d['value'], d['offset']) for d in r['dots']]
            clashes = sum(1 for i, a in enumerate(pts) for b in pts[i + 1:] if abs(a[0] - b[0]) < dx * 0.99 and abs(a[1] - b[1]) < dy * 0.99)
            self.assertEqual(clashes, 0)
        self.assertEqual(pptx_renderer.strip_model(panel, 6.0, 4.5, 0.0, 12.0)['rows'][0]['dots'][5]['offset'], model['rows'][0]['dots'][5]['offset'])

    def test_renderers(self):
        import html_renderer
        spec = self.spec()
        slide_spec, panel = self.strip(spec)
        idx = len(spec['slides']) + (spec.get('appendix_slides') or []).index(slide_spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/s.pptx')
        slide = content_slides(deck)[idx]
        chart = next(sh.chart for sh in slide.shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        self.assertEqual(str(chart.chart_type), 'XY_SCATTER (-4169)')
        series = list(chart.plots[0].series)
        self.assertEqual(len(series), 5)  # context, focal and one median tick per row
        self.assertEqual(len(list(series[1].points)), 3)
        names = [sh.name for sh in slide.shapes]
        self.assertEqual(names.count('pai:strip_band'), 3)
        self.assertLess(names.index('pai:strip_band'), next(i for i, sh in enumerate(slide.shapes) if getattr(sh, 'has_chart', False) and sh.has_chart))
        values = [sh.text_frame.text for sh in slide.shapes if sh.name == 'pai:strip_value']
        self.assertEqual(values, ['9.1 min · rank 7', '6.1 min · rank 6', '5.3 min · rank 7'])
        lefts = {round(sh.left / 914400, 3) for sh in slide.shapes if sh.name == 'pai:strip_value'}
        self.assertEqual(len(lefts), 1)  # one aligned column
        self.assertIn('Slowest fifth', [sh.text_frame.text for sh in slide.shapes if sh.name == 'pai:strip_band_name'])
        page = html_renderer.compile_html(spec, self.work / 'output/s.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('class="strip-band"'), 3)
        self.assertEqual(page.count('strip-focal'), 3)
        self.assertIn('9.1 min · rank 7', page)
        self.assertEqual(len(html_renderer.export_slide_pngs(spec, self.work / 'png')), len(spec['slides']) + len(spec['appendix_slides']))


class TimeAxes(CoffeeWorkspace, unittest.TestCase):
    """D-087 / ANTI-VIS-005: uneven year gaps and month ticks without a year."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def line_panel(self, spec):
        for s in spec['slides'] + (spec.get('appendix_slides') or []):
            for p in (s.get('visual_spec') or {}).get('panels') or []:
                if p.get('chart_family') == 'line_chart':
                    return s, p
        raise AssertionError('no line chart in the coffee benchmark')

    def relabel(self, panel, cats):
        old = panel['x_axis']['categories'][:len(cats)]
        panel['x_axis']['categories'] = cats
        for ser in panel['series']:
            ser['data_points'] = [dict(dp, category=cats[old.index(dp['category'])]) for dp in ser['data_points'] if dp['category'] in old]

    def test_rules(self):
        self.assertFalse([w for w in self.result(self.spec())['warnings'] if 'ANTI-VIS-005' in w])
        spec = self.spec()
        slide, panel = self.line_panel(spec)
        self.relabel(panel, ['1990', '2000', '2010', '2015', '2020'])
        self.assertIn('unequal gaps', ' '.join(self.result(spec)['warnings']))
        panel['time_spacing_reason'] = 'Only census years are reported.'
        self.assertNotIn('unequal gaps', ' '.join(self.result(spec)['warnings']))
        spec = self.spec()
        slide, panel = self.line_panel(spec)
        self.relabel(panel, ['4 Feb', '20 Jun', '4 Nov', '21 Mar'])
        slide['word_jobs']['chart_title'] = 'Orders per day'
        panel['panel_chart_title'] = 'All stores'
        slide['word_jobs']['source_footnote'] = 'Source: store tills.'
        self.assertIn('no year', ' '.join(self.result(spec)['warnings']))
        slide['word_jobs']['chart_title'] = 'Orders per day, 2025'
        self.assertNotIn('no year', ' '.join(self.result(spec)['warnings']))


class EqualLineAndSideTotals(CoffeeWorkspace, unittest.TestCase):
    """D-088: the y = x equal-change line on scatter plots and side-total brackets on diverging stacks."""
    VI = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def result(self, spec, work=None):
        return validate_spec.validate_slide_spec_dict(spec, 't', work or self.work)

    def scatter(self, spec):
        slide = next(s for s in spec.get('appendix_slides') or [] if (s.get('visual_spec') or {}).get('panels', [{}])[0].get('chart_family') == 'scatter_plot')
        return slide, slide['visual_spec']['panels'][0]

    def same_unit(self, panel):
        panel['x_axis'].update(min=-6, max=8, number_format='0')
        panel['y_axis'].update(min=-6, max=8, number_format='0')
        panel['reference_lines'] = [{'axis': 'diagonal', 'label': 'Equal'}]
        panel['section_labels'] = []

    def test_diagonal_rules_and_render(self):
        import html_renderer
        spec = self.spec()
        slide, panel = self.scatter(spec)
        panel['reference_lines'] = [{'axis': 'diagonal'}]
        self.assertIn('same range and number format', ' '.join(self.result(spec)['errors']))
        spec = self.spec()
        slide, panel = self.scatter(spec)
        self.same_unit(panel)
        self.assertFalse([e for e in self.result(spec)['errors'] if 'D-088' in e or 'reference line' in e])
        idx = len(spec['slides']) + spec['appendix_slides'].index(slide)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/d.pptx')
        sl = content_slides(deck)[idx]
        chart = next(sh.chart for sh in sl.shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        ref = list(chart.plots[0].series)[2]
        xs = [float(v) for v in ref._element.xpath('./c:xVal//c:v/text()')]
        ys = [float(v) for v in ref._element.xpath('./c:yVal//c:v/text()')]
        self.assertEqual(xs, ys)
        self.assertEqual((xs[0], xs[-1]), (-6.0, 8.0))
        self.assertIn('Equal', [sh.text_frame.text for sh in sl.shapes if sh.name == 'pai:diagonal_label'])
        mini = {'reference_lines': [{'axis': 'diagonal'}]}
        groups = [{'visual_role': 'focal_primary_tier1', 'data_points': [{'x_value': 6, 'value': 2}, {'x_value': 5, 'value': 4}]},
                  {'visual_role': 'context_greyscale', 'data_points': [{'x_value': 2, 'value': 6}, {'x_value': 1, 'value': 3}]}]
        self.assertTrue(pptx_renderer.scatter_section_is_focal(mini, groups, 7.0, 1.0))  # below y = x
        self.assertFalse(pptx_renderer.scatter_section_is_focal(mini, groups, 1.0, 7.0))  # above y = x
        page = html_renderer.compile_html(spec, self.work / 'output/d.html').read_text(encoding='utf-8')
        self.assertIn('class="diagonal-label"', page)

    def test_side_totals(self):
        import html_renderer
        spec = yaml.safe_load((self.VI / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        slide = next(s for s in spec['slides'] + (spec.get('appendix_slides') or [])
                     if any(p.get('side_totals') == 'brackets' for p in (s.get('visual_spec') or {}).get('panels') or []))
        panel = slide['visual_spec']['panels'][0]
        model = pptx_renderer.side_totals_model(panel, panel['series'], panel['x_axis']['categories'], '#FFFFFF')
        self.assertEqual([[round(t) for _, _, t, _ in row] for row in model], [[42, 27], [31, 35], [22, 50]])
        self.assertTrue(all(lo < hi for row in model for lo, hi, _, _ in row))
        idx = (spec['slides'] + (spec.get('appendix_slides') or [])).index(slide)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/v.pptx')
        sl = content_slides(deck)[idx]
        self.assertEqual([sh.text_frame.text for sh in sl.shapes if sh.name == 'pai:side_total'], ['42', '27', '31', '35', '22', '50'])
        self.assertEqual(sum(1 for sh in sl.shapes if sh.name == 'pai:side_bracket'), 18)
        page = html_renderer.compile_html(spec, self.work / 'output/v.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('class="side-total"'), 6)
        panel['orientation'] = 'vertical'
        self.assertIn('only to horizontal diverging stacks', ' '.join(self.result(spec, self.VI)['errors']))


class SideColumn(unittest.TestCase):
    """D-095: a side column of changes beside a horizontal bar chart (showcase slide 3, right panel)."""
    RUN = ROOT / '50_evals/runs/showcase_en_coffee_editorial'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_d095_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name) / 'ws'
        shutil.copytree(self.RUN, self.work)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)
        self.spec = yaml.safe_load((self.work / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        self.idx = next(i for i, sl in enumerate(self.spec['slides']) if any(p.get('side_column') for p in sl['visual_spec']['panels']))
        self.panel = next(p for p in self.spec['slides'][self.idx]['visual_spec']['panels'] if p.get('side_column'))

    def errors(self):
        return validate_spec.validate_slide_spec_dict(self.spec, 't', self.work)['errors']

    def test_text_and_rows(self):
        self.assertEqual([pptx_renderer.side_column_text(v, 'en') for v in (-22, -0.5, 3, 0)], ['−22', '−0.5', '+3', '0'])
        self.assertEqual(pptx_renderer.side_column_text(-0.5, 'vi'), '−0,5')
        model = pptx_renderer.side_column_model(self.panel, self.panel['x_axis']['categories'], '#FFFFFF', 'en')
        self.assertEqual(model['title'], 'Against plan')
        self.assertEqual([r[0] for r in model['rows']], ['−22', '−2', '−6', '0'])
        self.assertEqual([r[2] for r in model['rows']], [True, False, False, False])  # only the focal bar's row is bold
        self.assertIsNotNone(model['rows'][0][1])
        self.assertTrue(all(r[1] is None for r in model['rows'][1:]))
        self.assertIsNone(pptx_renderer.side_column_model({**self.panel, 'chart_family': 'vertical_bar_chart'}, [], '#FFFFFF', 'en'))

    def test_renderers_draw_one_row_per_bar(self):
        import html_renderer
        deck = pptx_renderer.compile_pptx(self.spec, self.work / 'output/s.pptx')
        sl = content_slides(deck)[self.idx]
        rows = sorted((sh for sh in sl.shapes if sh.name == 'pai:side_column'), key=lambda sh: sh.top)
        self.assertEqual([sh.text_frame.text for sh in rows], ['−22', '−2', '−6', '0'])
        self.assertEqual([sh.text_frame.text for sh in sl.shapes if sh.name == 'pai:side_column_title'], ['Against plan'])
        gaps = [b.top - a.top for a, b in zip(rows, rows[1:])]
        self.assertLess(max(gaps) - min(gaps), 3000)  # rows keep one spacing, the bars' band
        chart = next(sh for sh in sl.shapes if getattr(sh, 'has_chart', False) and sh.top < rows[0].top < sh.top + sh.height)
        self.assertGreaterEqual(rows[0].left, chart.left + chart.width * 0.6)  # in the strip right of the plot
        page = html_renderer.compile_html(self.spec, self.work / 'output/s.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('class="side-column"'), 4)
        self.assertEqual(page.count('class="side-column-title"'), 1)

    def test_validator(self):
        self.assertEqual(self.errors(), [])
        self.panel['chart_family'] = 'vertical_bar_chart'
        self.assertIn('applies only to `horizontal_bar_chart`', ' '.join(self.errors()))
        self.panel['chart_family'] = 'horizontal_bar_chart'
        self.panel['side_column']['data_points'].pop()
        self.assertIn('each category of `x_axis.categories` exactly once', ' '.join(self.errors()))
        self.panel['side_column']['data_points'].append({'category': 'Bakers', 'value': 5.0, 'source_cell_ref': 'roles.csv!R5C3,R5C2', 'aggregation': 'diff'})
        self.assertIn('does not match source', ' '.join(self.errors()))  # 5 is not 60 - 60: the column is traced
        self.panel['side_column']['data_points'][-1]['value'] = 0.0
        self.panel['side_column']['title'] = ' '
        self.assertIn('must name the reference and unit', ' '.join(self.errors()))


class PillowPanelFindings(unittest.TestCase):
    """Pillow previews draw each panel's finding above its chart on paired slides (BACKLOG, D-075)."""
    RUN = ROOT / '50_evals/runs/showcase_en_coffee_editorial'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_pvf_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def drawn_texts(self, spec, name):
        import html_renderer
        seen, real = [], html_renderer.draw_colored_paragraph_pil

        def spy(draw, **kw):
            seen.append(str(kw.get('text', '')))
            return real(draw, **kw)
        html_renderer.draw_colored_paragraph_pil = spy
        try:
            html_renderer.export_slide_pngs(spec, self.work / name)
        finally:
            html_renderer.draw_colored_paragraph_pil = real
        return seen

    def test_headline_and_text_are_drawn(self):
        spec = yaml.safe_load((self.RUN / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        paired = next(sl for sl in spec['slides'] if sl['layout_spec']['layout_type'] == 'two_sided_paired_views')
        panels = paired['visual_spec']['panels']
        heads = [p['panel_headline']['text'] for p in panels]
        bodies = [p['panel_text'] for p in panels]
        drawn = self.drawn_texts(spec, 'a')
        for text in heads + bodies:  # the coffee deck is standalone, so the short text shows too
            self.assertIn(text, drawn)
        spec['deck_meta']['delivery_mode'] = 'live'
        live = self.drawn_texts(spec, 'b')
        self.assertTrue(all(h in live for h in heads))
        self.assertFalse(any(b in live for b in bodies))  # a live talk keeps the text in the speaker notes
        for p in panels:
            p.pop('panel_headline'), p.pop('panel_text')
        bare = self.drawn_texts(spec, 'c')
        self.assertFalse(any(t in bare for t in heads + bodies))


class EditorialTemplate(CoffeeWorkspace, unittest.TestCase):
    """D-089 (Editorial step 4): the generated template and the doctor font check."""

    def build(self, editorial):
        spec = self.spec()
        if editorial:
            spec['deck_meta']['design_system'] = 'editorial'
        from pptx import Presentation
        path = pptx_renderer.compile_pptx(spec, self.work / f'output/t_{int(editorial)}.pptx')
        return spec, Presentation(str(path))

    def theme(self, prs):
        return prs.slide_master.part.part_related_by(pptx_renderer.RT.THEME).blob.decode('utf-8')

    def test_editorial_template(self):
        spec, prs = self.build(True)
        self.assertEqual([l.name for l in prs.slide_layouts], ['Title', 'Content', 'Section Divider', 'Closing'])
        theme = self.theme(prs)
        self.assertIn('<a:majorFont><a:latin typeface="Aptos Display"', theme)
        self.assertIn('<a:minorFont><a:latin typeface="Aptos"', theme)
        self.assertIn('<a:dk1><a:srgbClr val="18202B"/>', theme)
        focal = spec['deck_meta']['theme_palette']['two_tier_accent']['primary_focal_hex'].lstrip('#').upper()
        self.assertIn(f'<a:accent1><a:srgbClr val="{focal}"/>', theme)
        names = [s.slide_layout.name for s in prs.slides]
        self.assertEqual(names[0], 'Title')
        self.assertEqual(names[len(spec['slides'])], 'Closing')  # slide 0 is the title slide
        self.assertTrue(all(n == 'Content' for n in names[1:len(spec['slides'])]))
        self.assertTrue(all(s.shapes.title is not None for s in prs.slides))  # every layout keeps the title placeholder

    def test_brand_font_and_classic(self):
        spec = self.spec()
        spec['deck_meta']['design_system'] = 'editorial'
        spec['deck_meta']['typography'] = {'font_family': 'Arial'}
        from pptx import Presentation
        prs = Presentation(str(pptx_renderer.compile_pptx(spec, self.work / 'output/b.pptx')))
        self.assertIn('<a:minorFont><a:latin typeface="Arial"', self.theme(prs))
        _, prs = self.build(False)
        self.assertIn('Title Only', [l.name for l in prs.slide_layouts])
        self.assertIn('typeface="Calibri"', self.theme(prs))

    def test_html_tick_labels_use_chart_text(self):
        spec = self.spec()
        classic = html_renderer.compile_html(spec, self.work / 'output/c.html').read_text(encoding='utf-8')
        spec['deck_meta']['design_system'] = 'editorial'
        editorial = html_renderer.compile_html(spec, self.work / 'output/e.html').read_text(encoding='utf-8')
        tick = pptx_renderer.chrome_token(spec['deck_meta'], 'chart_text', '')
        self.assertTrue(tick)
        self.assertNotIn(f'fill="{tick}"', classic)
        self.assertIn(f'fill="{tick}" font-size', editorial)

    def test_doctor_font_check(self):
        sys.path.insert(0, str(ROOT / '40_plugin/scripts'))
        import deckctl
        found = deckctl.aptos_font_found()
        self.assertTrue(found is None or 'ptos' in found)

    def test_doctor_names_unreadable_font_folders(self):
        """Run 5 §5.6: in Codex's sandbox the cloud-font cache could not be read, and doctor said Aptos was missing."""
        with patch.object(deckctl, 'registered_aptos', return_value='the user font list (C:/x/Aptos.ttf)'):
            self.assertEqual(deckctl.aptos_font_lookup(), ('the user font list (C:/x/Aptos.ttf)', []))
        with patch.object(deckctl, 'registered_aptos', return_value=None), \
             patch.object(Path, 'is_dir', return_value=True), \
             patch.object(Path, 'rglob', side_effect=PermissionError('denied')):
            found, unread = deckctl.aptos_font_lookup()
            self.assertIsNone(found)
            self.assertTrue(any('CloudFonts' in u for u in unread), unread)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                deckctl.doctor()
            line = next(l for l in out.getvalue().splitlines() if 'Aptos font' in l)
            self.assertIn('not checked', line)
            self.assertNotIn('not found', line)

    def test_html_qa_profiles_are_removed(self):
        """Run 5 §5.5: four `pai_html_qa_*` folders were left in the workspace after the browser crashed."""
        import html_qa
        import os
        import time
        tmp = self.work / 'tmp'
        tmp.mkdir()
        with patch.object(tempfile, 'tempdir', str(tmp)):
            stale = tmp / 'pai_html_qa_old'
            fresh = tmp / 'pai_html_qa_new'
            other = tmp / 'someone_else_old'
            for d in (stale, fresh, other):
                (d / 'Default').mkdir(parents=True)
            past = time.time() - 7200
            for d in (stale, other):
                os.utime(d, (past, past))
            html_qa.sweep_stale_profiles()
            self.assertEqual(sorted(p.name for p in tmp.iterdir()), ['pai_html_qa_new', 'someone_else_old'])
            def crash(cmd, **kw):
                profile = next(c.split('=', 1)[1] for c in cmd if c.startswith('--user-data-dir='))
                (Path(profile) / 'Crashpad').mkdir()
                self.assertIn('--disable-crash-reporter', cmd)
                raise OSError('crash reporter failed to start')
            with patch.object(html_qa.subprocess, 'run', side_effect=crash):
                with self.assertRaises(OSError):
                    html_qa.run_headless('chrome.exe', 'file:///x', [], 100, 100)
            self.assertEqual(sorted(p.name for p in tmp.iterdir()), ['pai_html_qa_new', 'someone_else_old'])

    def test_libreoffice_retries_with_a_local_temp_folder(self):
        """Run 5 §5.5: the first LibreOffice run in Codex's sandbox exited 3221226505; a local temp folder and software drawing worked."""
        import subprocess
        import render_qa_pngs
        out = self.work / 'lo'
        out.mkdir()
        pptx = self.work / 'deck.pptx'
        calls = []
        def run(cmd, **kw):
            calls.append(kw.get('env'))
            if len(calls) == 1:
                return subprocess.CompletedProcess(cmd, 3221226505, '', 'crash')
            (out / 'deck.pdf').write_bytes(b'%PDF')
            return subprocess.CompletedProcess(cmd, 0, '', '')
        with patch.object(render_qa_pngs.subprocess, 'run', side_effect=run):
            self.assertEqual(render_qa_pngs.convert_pptx_to_pdf('soffice', pptx, out), out / 'deck.pdf')
        self.assertIsNone(calls[0])
        self.assertEqual(calls[1]['TMP'], str(out / 'lo_tmp'))
        self.assertEqual(calls[1]['SAL_DISABLESKIA'], '1')
        (out / 'deck.pdf').unlink()
        with patch.object(render_qa_pngs.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', 'no')):
            with self.assertRaisesRegex(RuntimeError, r'exit 1, then 1 on the retry'):
                render_qa_pngs.convert_pptx_to_pdf('soffice', pptx, out)


class WaterfallCharts(CoffeeWorkspace, unittest.TestCase):
    """D-067 / PAT-VIS-011: waterfall contract, validator rules, native build and the HTML mirror."""

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def waterfall(self, spec):
        slide = next(s for s in spec.get('appendix_slides') or [] if (s.get('visual_spec') or {}).get('panels', [{}])[0].get('chart_family') == 'waterfall_chart')
        return slide, slide['visual_spec']['panels'][0]

    def test_model_and_validator(self):
        self.assertFalse([e for e in self.result(self.spec())['errors'] if 'D-067' in e])
        spec = self.spec()
        _, panel = self.waterfall(spec)
        bars = pptx_renderer.waterfall_model(panel)
        self.assertEqual([(b['category'], b['kind'], b['lo'], b['hi']) for b in bars],
                         [('Baristas', 'down', -22.0, 0.0), ('Shift supervisors', 'down', -28.0, -22.0), ('Store managers', 'down', -30.0, -28.0), ('Net gap', 'total', -30.0, 0.0)])
        self.assertEqual(bars[-1]['label'], '\u221230')
        panel['y_axis']['min'], panel['y_axis']['max'] = -20, 0
        self.assertIn('lies outside the value axis', ' '.join(self.result(spec)['errors']))
        spec = self.spec()
        _, panel = self.waterfall(spec)
        panel['series'][0]['data_points'][0]['value'] = 5.0
        self.assertIn('crosses zero', ' '.join(self.result(spec)['errors']))
        spec = self.spec()
        _, panel = self.waterfall(spec)
        panel['waterfall_mode'] = 'full'
        self.assertIn('runs one `start`', ' '.join(self.result(spec)['errors']))

    def test_renderers(self):
        from pptx import Presentation
        import html_renderer
        spec = self.spec()
        slide_spec, panel = self.waterfall(spec)
        idx = len(spec['slides']) + (spec.get('appendix_slides') or []).index(slide_spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'output/w.pptx')
        slide = content_slides(deck)[idx]
        chart = next(sh.chart for sh in slide.shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        self.assertEqual(str(chart.chart_type), 'COLUMN_STACKED (52)')
        self.assertEqual([s.name for s in chart.plots[0].series], ['Base', 'Total', 'Decrease', 'Increase'])
        self.assertEqual(len([sh for sh in slide.shapes if sh.name == 'pai:waterfall_connector']), 3)
        self.assertEqual(len(chart._chartSpace.xpath('.//c:invertIfNegative[@val="0"]')), 4)
        page = html_renderer.compile_html(spec, self.work / 'output/w.html').read_text(encoding='utf-8')
        self.assertIn('Net gap', page)
        self.assertEqual(len(html_renderer.export_slide_pngs(spec, self.work / 'png')), len(spec['slides']) + len(spec['appendix_slides']))


class ScaleAnnotationUnits(CoffeeWorkspace, unittest.TestCase):
    """D-073: nominal vs ordinal bar order (PAT-VIS-004), marked-on-chart notes (PAT-VIS-012), table units and precision (PAT-VIS-006)."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def result(self, spec):
        return validate_spec.validate_slide_spec_dict(spec, 't', self.work)

    def bars(self, spec):
        return spec['slides'][1]['visual_spec']['panels'][0]

    def test_category_scale(self):
        spec = self.spec()
        bars = self.bars(spec)
        bars['series'] = bars['series'][:1]
        cats = bars['x_axis']['categories']
        vals = [dp['value'] for dp in bars['series'][0]['data_points']]
        self.assertEqual(vals, sorted(vals, reverse=True), 'fixture must start sorted')
        bars['category_scale'] = 'nominal'
        self.assertFalse([w for w in self.result(spec)['warnings'] if 'D-073' in w])
        bars['category_order'] = 'natural'
        self.assertIn('nominal categories have no order of their own', ' '.join(self.result(spec)['warnings']))
        bars.pop('category_order')
        bars['x_axis']['categories'] = list(reversed(cats))
        bars['series'][0]['data_points'] = list(reversed(bars['series'][0]['data_points']))
        self.assertIn('nominal categories are not sorted largest first', ' '.join(self.result(spec)['warnings']))
        bars['category_scale'], bars['category_order'] = 'ordinal', 'by_value'
        self.assertIn('ordinal categories', ' '.join(self.result(spec)['warnings']))
        bars['category_order'] = 'natural'
        self.assertFalse([w for w in self.result(spec)['warnings'] if 'D-073' in w])

    def test_annotation_anchor_and_cap(self):
        spec = self.spec()
        slide = spec['slides'][1]
        panel = self.bars(spec)
        pid, cats = panel['panel_id'], panel['x_axis']['categories']
        note = lambda anchor, **kw: dict({'text': 'The jump follows the change.', 'target_panel_id': pid, 'anchor_data_point': anchor}, **kw)
        slide['word_jobs']['annotations'] = [note(cats[0])]
        self.assertFalse([w for w in self.result(spec)['warnings'] if 'PAT-VIS-012' in w])
        slide['word_jobs']['annotations'] = [note('No such category')]
        self.assertIn("anchor 'No such category' is not a category or series", ' '.join(self.result(spec)['warnings']))
        slide['word_jobs']['annotations'] = [note(cats[1], anchor_end_data_point=cats[0])]
        self.assertIn('the span must run forward', ' '.join(self.result(spec)['warnings']))
        slide['word_jobs']['annotations'] = [note(cats[0]), note(cats[1]), note(cats[0])]
        self.assertIn('keep at most 2', ' '.join(self.result(spec)['warnings']))

    def test_table_unit_repeat_and_precision(self):
        self.RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'
        shutil.rmtree(self.work)
        shutil.copytree(self.RUN, self.work)
        spec = self.spec()
        table = spec['appendix_slides'][0]['table_spec']
        self.assertFalse([w for w in self.result(spec)['warnings'] if 'D-073' in w])
        rows = table['rows']
        for row in rows:
            row['cells']['sales']['formatted_label'] += '%'
        self.assertIn('every cell repeats the unit', ' '.join(self.result(spec)['warnings']))


class OnChartNotes(CoffeeWorkspace, unittest.TestCase):
    """D-074 / PAT-VIS-012: a short anchored note is drawn on a line or column chart (ring on a point, band across a span)."""
    RUN = ROOT / '50_evals/runs/bench_vi_bep_giao_do_an'

    def slide(self, spec):
        return next(sl for sl in spec['slides'] if sl['slide_id'] == 'slide_04')

    def notes(self, spec, *notes):
        sl = self.slide(spec)
        panel = sl['visual_spec']['panels'][0]
        sl['word_jobs']['annotations'] = [
            {'text': t, 'target_panel_id': panel['panel_id'], 'anchor_data_point': a, **({'anchor_end_data_point': e} if e else {})}
            for t, a, e in notes
        ]
        return panel

    def shapes(self, spec):
        from pptx import Presentation
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd.pptx')
        slide_no = [sl['slide_id'] for sl in spec['slides']].index('slide_04')
        return list(content_slides(deck)[slide_no].shapes)

    def test_point_and_span_are_drawn_on_the_chart(self):
        spec = self.spec()
        self.notes(spec, ('Giờ thấp: 20 đơn', '15:00', None), ('Đỉnh chiều: 56 đơn', '18:00', '19:00'))
        shapes = self.shapes(spec)
        names = [sh.name for sh in shapes]
        self.assertEqual(names.count('pai:event_band'), 1)
        chart_at = next(i for i, sh in enumerate(shapes) if getattr(sh, 'has_chart', False) and sh.has_chart)
        self.assertLess(names.index('pai:event_band'), chart_at)  # the band sits beneath the chart
        chart = shapes[chart_at]
        band = shapes[names.index('pai:event_band')]
        self.assertGreater(band.left, chart.left)
        self.assertLess(band.left + band.width, chart.left + chart.width)
        texts = [sh.text_frame.text for sh in shapes if sh.has_text_frame]
        for t in ('Giờ thấp: 20 đơn', 'Đỉnh chiều: 56 đơn'):
            self.assertEqual(texts.count(t), 1)  # drawn once: on the chart or, when no spot is clear, as a card
        on_chart = [sh for sh in shapes if sh.name == 'pai:annotation' and sh.shape_type == 17]  # text boxes
        self.assertTrue(on_chart)

    def test_long_notes_stay_cards_and_the_cap_holds(self):
        spec = self.spec()
        long_note = 'Một ghi chú dài quá mức không thể đặt lên biểu đồ mà không che các đường dữ liệu quan trọng'
        self.notes(spec, (long_note, '12:00', None))
        names = [sh.name for sh in self.shapes(spec)]
        self.assertNotIn('pai:event_ring', names)
        self.assertNotIn('pai:event_band', names)
        spec = self.spec()
        self.notes(spec, ('Một', '12:00', None), ('Hai', '14:00', None), ('Ba', '16:00', None))
        targets = chart_marks.note_targets(self.slide(spec), 'vi')
        self.assertEqual(sorted(targets), [0, 1])  # at most two notes per panel; the third is a card

    def section(self, spec):
        page = html_renderer.compile_html(spec, self.work / 'o.html').read_text(encoding='utf-8')
        return re.search(r'<section class="slide[^"]*" id="slide_04".*?</section>', page, re.S).group(0)

    def test_html_draws_the_same_notes(self):
        spec = self.spec()
        self.notes(spec, ('Đỉnh chiều: 56 đơn', '18:00', '19:00'))
        sec = self.section(spec)
        self.assertEqual(sec.count('class="event-band ann-note"'), 1)  # a band beneath the data
        self.assertLess(sec.index('event-band'), sec.index('chart-series'))
        self.assertIn('class="annotation-note"', sec)
        self.assertNotIn('class="ann-card"', sec)  # drawn on the chart, so no card
        self.assertIn('rec-card', sec)
        long_note = 'Một ghi chú dài quá mức không thể đặt lên biểu đồ mà không che các đường dữ liệu quan trọng'
        spec = self.spec()
        self.notes(spec, (long_note, '12:00', None))
        sec = self.section(spec)
        self.assertNotIn('event-band', sec)
        self.assertEqual(sec.count('class="ann-card"'), 1)

    def test_unmatched_anchor_and_bar_value(self):
        spec = self.spec()
        sl = self.slide(spec)
        self.notes(spec, ('Nope', 'no such hour', None))
        self.assertEqual(chart_marks.note_targets(sl, 'vi'), {})
        panel = sl['visual_spec']['panels'][0]
        self.assertEqual(chart_marks.find_category(panel['x_axis']['categories'], '12:00'), panel['x_axis']['categories'].index('12:00'))


class NumberedMarks(CoffeeWorkspace, unittest.TestCase):
    """D-127 / PAT-VIS-017: numbered marks on a single-series bar chart, paired with numbered text items (EN, columns)."""
    RUN = ROOT / '50_evals/runs/bench_en_nurse_staffing'
    SLIDE = 'slide_02'
    TEXTS = ('The fixed team clears more patients per shift', 'The current roster is the baseline to beat', 'Short note')

    def slide(self, spec):
        return next(sl for sl in spec['slides'] if sl['slide_id'] == self.SLIDE)

    def panel(self, spec):
        return self.slide(spec)['visual_spec']['panels'][0]

    def marks(self, spec, *marks):
        """(text, marker, anchor, end) per annotation; marker None leaves the field out."""
        pid = self.panel(spec)['panel_id']
        self.slide(spec)['word_jobs']['annotations'] = [
            {'text': t, 'target_panel_id': pid, 'anchor_data_point': a, **({'marker': m} if m is not None else {}), **({'anchor_end_data_point': e} if e else {})}
            for t, m, a, e in marks
        ]

    def warns(self, spec):
        return [w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'PAT-VIS-017' in w]

    def names(self, spec):
        deck = pptx_renderer.compile_pptx(spec, self.work / 'm.pptx')
        slide_no = [sl['slide_id'] for sl in spec['slides']].index(self.SLIDE)
        return list(content_slides(deck)[slide_no].shapes)

    def section(self, spec):
        page = html_renderer.compile_html(spec, self.work / 'm.html').read_text(encoding='utf-8')
        return re.search(rf'<section class="slide[^"]*" id="{self.SLIDE}".*?</section>', page, re.S).group(0)

    def test_benchmark_raises_nothing(self):
        self.assertEqual(self.warns(self.spec()), [])

    def test_two_marks_pair_with_numbered_items(self):
        spec = self.spec()
        cats = self.panel(spec)['x_axis']['categories']
        self.marks(spec, (self.TEXTS[0], 1, cats[-1], None), (self.TEXTS[1], 2, cats[0], None))
        self.assertEqual(self.warns(spec), [])
        targets = chart_marks.mark_targets(self.slide(spec))
        self.assertEqual([t['number'] for _, t in sorted(targets.items())], [1, 2])
        self.assertEqual(chart_marks.note_targets(self.slide(spec), spec['deck_meta'].get('deck_language', 'en')), {})  # never also a note
        shapes = self.names(spec)
        dots = [sh for sh in shapes if sh.name == 'pai:mark_number']
        self.assertEqual(sorted(sh.text_frame.text for sh in dots), ['1', '1', '2', '2'])  # one on the chart, one on its item
        self.assertNotIn('pai:event_ring', [sh.name for sh in shapes])
        texts = [sh.text_frame.text for sh in shapes if sh.has_text_frame]
        for t in self.TEXTS[:2]:
            self.assertEqual(texts.count(t), 1)
        sec = self.section(spec)
        self.assertEqual(sec.count('class="ann-note numbered-mark"'), 2)
        self.assertEqual(sec.count('class="mark-badge"'), 2)
        self.assertNotIn('event-ring', sec)

    def test_outline_around_adjacent_bars(self):
        spec = self.spec()
        cats = self.panel(spec)['x_axis']['categories']
        self.marks(spec, (self.TEXTS[0], 1, cats[0], cats[1]))
        self.assertEqual(self.warns(spec), [])
        names = [sh.name for sh in self.names(spec)]
        self.assertEqual(names.count('pai:mark_outline'), 1)
        self.assertEqual(names.count('pai:mark_number'), 2)
        self.assertNotIn('pai:event_band', names)
        sec = self.section(spec)
        self.assertEqual(sec.count('class="mark-outline"'), 1)
        self.assertNotIn('event-band', sec)

    def test_pairs_order_and_count(self):
        spec = self.spec()
        cats = self.panel(spec)['x_axis']['categories']
        self.marks(spec, (self.TEXTS[0], 2, cats[-1], None), (self.TEXTS[1], 1, cats[0], None))
        self.assertTrue(any('number them 1, 2, 3 in the order' in w for w in self.warns(spec)))
        self.marks(spec, (self.TEXTS[0], 1, cats[-1], None), (self.TEXTS[1], 1, cats[0], None))
        self.assertTrue(any('share one mark number' in w for w in self.warns(spec)))
        self.marks(spec, (self.TEXTS[0], 4, cats[-1], None))
        self.assertTrue(any('`marker` is a number from 1 to 3' in w for w in self.warns(spec)))
        self.marks(spec, ('', 1, cats[-1], None))
        self.assertTrue(any('has no text item' in w for w in self.warns(spec)))
        self.marks(spec, *[(self.TEXTS[0], n, cats[0], None) for n in (1, 2, 3, 4)])
        self.assertTrue(any('4 numbered marks on one chart' in w for w in self.warns(spec)))

    def test_anchors_resolve(self):
        spec = self.spec()
        cats = self.panel(spec)['x_axis']['categories']
        self.marks(spec, (self.TEXTS[0], 1, 'No such category', None))
        self.assertTrue(any("is not a category of panel" in w for w in self.warns(spec)))
        self.assertEqual(chart_marks.mark_targets(self.slide(spec)), {})
        self.marks(spec, (self.TEXTS[0], 1, cats[1], cats[0]))
        self.assertTrue(any('an outline runs from' in w for w in self.warns(spec)))

    def test_unsupported_chart_drops_the_numbers(self):
        spec = self.spec()
        panel = self.panel(spec)
        cats = panel['x_axis']['categories']
        panel['series'][0]['data_points'][0]['value'] = -abs(panel['series'][0]['data_points'][0]['value'])
        self.marks(spec, (self.TEXTS[0], 1, cats[-1], None))
        self.assertTrue(any('has a negative value' in w for w in self.warns(spec)))
        self.assertEqual(chart_marks.mark_targets(self.slide(spec)), {})
        self.assertNotIn('pai:mark_number', [sh.name for sh in self.names(spec)])
        self.assertNotIn('mark-badge', self.section(spec))
        spec = self.spec()
        panel = self.panel(spec)
        panel['series'].append(copy.deepcopy(panel['series'][0]))
        panel['series'][1]['series_name'] = 'Copy'
        self.marks(spec, (self.TEXTS[0], 1, cats[-1], None))
        self.assertTrue(any('series, not one' in w for w in self.warns(spec)))

    def test_mark_and_note_on_one_bar(self):
        spec = self.spec()
        panel = self.panel(spec)
        panel['chart_family'] = 'vertical_bar_chart'  # notes go on columns (D-074)
        cats = panel['x_axis']['categories']
        self.marks(spec, (self.TEXTS[0], 1, cats[-1], None), (self.TEXTS[2], None, cats[-1], None))
        self.assertTrue(any('point at the same bars' in w for w in self.warns(spec)))


class NumberedMarksVi(NumberedMarks):
    """PAT-VIS-017 on a Vietnamese deck with horizontal bars."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'
    SLIDE = 'slide_02'
    TEXTS = ('Hai khó khăn đầu chiếm phần lớn câu trả lời', 'Khó khăn cuối ít gặp nhưng cần kiểm tra lại', 'Ghi chú ngắn')


class EstimateChecks(CoffeeWorkspace, unittest.TestCase):
    """D-128 / PAT-VIS-016: an estimate recomputes from its drivers, shows its basis line and has a driver table (EN)."""
    RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'
    TEXTS = ('Base rate', 'Visits per week', 'Weeks open', 'Assumes the pilot keeps its current hours.', 'Visits per week moves the estimate most.',
             'Estimate drivers, low and high', 'Driver')

    def warns(self, spec):
        return [w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'PAT-VIS-016' in w]

    def shown_point(self, spec):
        for sl in spec['slides']:
            for p in (sl.get('visual_spec') or {}).get('panels') or []:
                if p.get('chart_family') in ('vertical_bar_chart', 'horizontal_bar_chart', 'line_chart'):
                    for dp in p['series'][0]['data_points']:
                        if isinstance(dp.get('value'), (int, float)) and dp['value'] > 0:
                            return sl, dp
        raise AssertionError('no positive chart point in the fixture')

    def build(self, spec, with_table=True):
        """Show one chart value as estimate x * y * z, with ranges, a basis line and a driver table in the appendix."""
        sl, dp = self.shown_point(spec)
        v = float(dp['value'])
        x = v / 4.0
        drivers = [
            {'driver_id': 'x', 'label': self.TEXTS[0], 'value': x, 'value_label': f'{x:g}', 'basis': 'Pilot records', 'range': {'low': 0.8 * x, 'high': 1.2 * x, 'basis': 'Plus or minus a fifth'}},
            {'driver_id': 'y', 'label': self.TEXTS[1], 'value': 2.0, 'value_label': '2', 'basis': 'Pilot records', 'range': {'low': 1.5, 'high': 2.5, 'basis': 'Seasonal spread'}},
            {'driver_id': 'z', 'label': self.TEXTS[2], 'value': 2.0, 'value_label': '2', 'basis': 'Calendar', 'range': {'low': 1.8, 'high': 2.0, 'basis': 'Closures'}},
        ]
        spec['estimates'] = [{'estimate_id': 'est', 'value': v, 'formula': 'x * y * z', 'assumptions': [self.TEXTS[3]], 'drivers': drivers}]
        dp.pop('source_cell_ref', None)
        dp.pop('aggregation', None)
        dp['estimate_id'] = 'est'
        sl['word_jobs']['basis_line'] = f'{x:g} × 2 × 2'
        if not with_table:
            return sl, dp
        rows = []
        for d in sorted(drivers, key=lambda d: -abs(self.result(drivers, d['driver_id'], d['range']['high']) - self.result(drivers, d['driver_id'], d['range']['low']))):
            lo, hi = d['range']['low'], d['range']['high']
            cell = lambda val: {'value': round(val, 4), 'formatted_label': f'{round(val, 4):g}'}
            rows.append({'row_id': d['driver_id'], 'cells': {
                'driver': {'text': d['label']}, 'low': cell(lo), 'high': cell(hi),
                'result_low': cell(self.result(drivers, d['driver_id'], lo)), 'result_high': cell(self.result(drivers, d['driver_id'], hi))}})
        spec.setdefault('appendix_slides', []).append({
            'slide_id': 'slide_drivers', 'slide_number': len(spec['slides']) + len(spec['appendix_slides']) + 1, 'arc_stage': 'appendix',
            'layout_spec': {'layout_type': 'data_table', 'upper_left_z_anchor': True, 'grid_alignment_verified': True},
            'word_jobs': {'takeaway_title': {'text': self.TEXTS[4], 'token_count': len(self.TEXTS[4].split()), 'sentence_case_verified': True, 'active_verb_verified': True},
                          'no_triple_headline_repetition_verified': True, 'direct_labels_mode': 'none_statement_slide', 'annotations': [], 'source_footnote': 'Source: pilot records.'},
            'table_spec': {
                'g3_tradeoff_record': {'selected_option_summary': 'Driver table', 'shows': 'Each driver range', 'obscures': 'Joint moves', 'rejected_alternatives': ['Tornado chart']},
                'table_title': self.TEXTS[5],
                'columns': [{'col_id': 'driver', 'header': self.TEXTS[6], 'kind': 'text'}] + [{'col_id': c, 'header': c, 'kind': 'number', 'number_format': '0.0'} for c in ('low', 'high', 'result_low', 'result_high')],
                'rows': rows, 'focal': {'kind': 'row', 'row_id': rows[0]['row_id']}, 'sensitivity_for': 'est'}})
        return sl, dp

    @staticmethod
    def result(drivers, key, val):
        env = {d['driver_id']: d['value'] for d in drivers}
        env[key] = val
        return env['x'] * env['y'] * env['z']

    def table(self, spec):
        return next(s for s in spec['appendix_slides'] if s['slide_id'] == 'slide_drivers')['table_spec']

    def test_benchmark_raises_nothing(self):
        self.assertEqual(self.warns(self.spec()), [])

    def test_clean_estimate_is_quiet_and_rendered(self):
        spec = self.spec()
        sl, _ = self.build(spec)
        self.assertEqual(self.warns(spec), [])
        self.assertEqual([r['row_id'] for r in self.table(spec)['rows']], ['y', 'x', 'z'])  # by swing
        res = validate_spec.validate_slide_spec_dict(spec, 't', self.work)
        self.assertFalse([e for e in res['errors'] if 'source_cell_ref' in e and ('slide_drivers' in e or sl['slide_id'] in e)])
        deck = pptx_renderer.compile_pptx(spec, self.work / 'e.pptx')
        slide_no = [s['slide_id'] for s in spec['slides']].index(sl['slide_id'])
        basis = [sh.text_frame.text for sh in content_slides(deck)[slide_no].shapes if sh.name == 'pai:basis_line']
        self.assertEqual(len(basis), 1)
        self.assertTrue(basis[0].startswith(('Basis: ', 'Cơ sở: ')))
        page = html_renderer.compile_html(spec, self.work / 'e.html').read_text(encoding='utf-8')
        shown = sum(1 for s in spec['slides'] + (spec.get('appendix_slides') or []) if (s.get('word_jobs') or {}).get('basis_line'))
        self.assertEqual(page.count('class="reading-note basis-line"'), shown)  # the benchmark's own basis lines too (D-124 §2)

    def test_formula_and_declaration(self):
        spec = self.spec()
        self.build(spec)
        est = spec['estimates'][0]
        est['value'] *= 2
        self.assertTrue(any('`formula` gives' in w for w in self.warns(spec)))
        est['value'] /= 2
        est['formula'] = '__import__("os")'
        self.assertTrue(any('is not plain arithmetic' in w for w in self.warns(spec)))
        est['formula'] = 'x * y * w'
        self.assertTrue(any('which no driver defines' in w for w in self.warns(spec)))
        est['formula'] = 'x * y * z'
        est['assumptions'] = []
        self.assertTrue(any('at least one assumption' in w for w in self.warns(spec)))
        est['assumptions'] = [self.TEXTS[3]]
        est['drivers'][2].pop('basis')
        self.assertTrue(any('drivers.z' in w and 'is traced' in w for w in self.warns(spec)))
        est['drivers'][2]['basis'] = 'Calendar'
        est['drivers'][2]['range'] = {'low': 2.5, 'high': 3.0, 'basis': 'x'}
        self.assertTrue(any('outside its range' in w for w in self.warns(spec)))
        est['drivers'][2].pop('range')
        self.assertTrue(any('gives each a `range`' in w for w in self.warns(spec)))

    def test_basis_on_the_slide(self):
        spec = self.spec()
        sl, dp = self.build(spec)
        sl['word_jobs']['basis_line'] = '2 × 2'
        self.assertTrue(any('does not show' in w for w in self.warns(spec)))
        sl['word_jobs'].pop('basis_line')
        self.assertTrue(any('give its build in `word_jobs.basis_line`' in w for w in self.warns(spec)))
        spec = self.spec()
        sl, dp = self.build(spec)
        spec['estimates'][0]['value'] += 1000
        spec['estimates'][0]['formula'] = f"x * y * z + 1000"
        self.assertTrue(any(f"but estimate 'est' is" in w for w in self.warns(spec)))
        dp['estimate_id'] = 'nope'
        self.assertTrue(any("'nope' is not in `estimates`" in w for w in self.warns(spec)))

    def test_driver_table(self):
        spec = self.spec()
        self.build(spec, with_table=False)
        self.assertTrue(any('needs a driver table' in w for w in self.warns(spec)))
        spec = self.spec()
        self.build(spec)
        rows = self.table(spec)['rows']
        rows[0], rows[1] = rows[1], rows[0]
        self.assertTrue(any('largest first' in w for w in self.warns(spec)))
        rows[0], rows[1] = rows[1], rows[0]
        self.table(spec)['focal'] = {'kind': 'row', 'row_id': rows[2]['row_id']}
        self.assertTrue(any('one focal row' in w for w in self.warns(spec)))
        self.table(spec)['focal'] = {'kind': 'row', 'row_id': rows[0]['row_id']}
        rows[1]['cells']['result_high']['value'] *= 1.5
        self.assertTrue(any('`result_high` is' in w for w in self.warns(spec)))
        rows.pop()
        self.assertTrue(any('has no row for z' in w for w in self.warns(spec)))


class EstimateChecksVi(EstimateChecks):
    """PAT-VIS-016 on a Vietnamese deck."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'
    TEXTS = ('Mức cơ sở', 'Lượt mỗi tuần', 'Số tuần mở cửa', 'Giả định thí điểm giữ giờ mở cửa hiện tại.', 'Lượt mỗi tuần làm ước tính dao động nhiều nhất.',
             'Các yếu tố của ước tính, mức thấp và cao', 'Yếu tố')


class DecisionAudit(CoffeeWorkspace, unittest.TestCase):
    """D-129 / PAT-STR-005: the decision audit at G2, placed, traced, gated and kept within the base case (EN)."""
    RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'
    ALTERNATIVE = ('Extend evening hours', 0.4, 'initiatives.csv!R4C3')
    RANGE_OK = (1.5, 2.4, 2.8)          # the closing title states 2.4, the base
    RANGE_EDGE = (1.5, 2.0, 2.4)        # the same title now states the high case
    TITLE_OLD, TITLE_NEW = 'recover $2.4M', 'recover up to $2.4M'
    EDGE_SLIDE = 'Storyline Slide 4'
    TEXTS = ('Hiring takes eight weeks', 'Recovery starts later', 'Fill rate of the open roles', 'Recovery after the quarter',
             'After one quarter', 'Pause the hiring drive', 'Sales recovery', 'Stop the refresh')

    def path(self):
        return self.work / 'artifacts/storyline.md'

    def audit(self, rng=None):
        t = self.TEXTS
        low, base, high = rng or self.RANGE_OK
        option, value, ref = self.ALTERNATIVE
        return {
            'constraints': [{'item': t[0], 'kind': 'constraint', 'effect': t[1], 'placement': 'appendix'}],
            'strongest_alternative': {'option': option, 'result': option, 'value': value, 'source_cell_ref': ref, 'placement': 'main'},
            'flip_point': {'input': t[2], 'value': 50, 'basis': t[2], 'placement': 'appendix'},
            'range': {'metric': t[6], 'low': low, 'base': base, 'high': high, 'basis': t[6], 'placement': 'main'},
            'gates_placement': 'appendix',
            'gates': [
                {'metric': t[3], 'threshold': low, 'when': t[4], 'response': t[5], 'basis': t[6], 'placement': 'appendix'},
                {'metric': t[6], 'threshold': low, 'when': t[4], 'response': t[7], 'basis': t[6], 'placement': 'appendix'},
            ],
        }

    def set_storyline(self, audit, title_from=None, title_to=None):
        fm, body, _ = validate_spec.parse_markdown_frontmatter(self.path())
        if audit is None:
            fm.pop('decision_audit', None)
        else:
            fm['decision_audit'] = audit
        fm['checkpoint_g2_status'] = 'draft'
        fm['checkpoint_g3_status'] = 'pending'
        fm.pop('approvals', None)
        if title_from:
            self.assertIn(title_from, body)
            body = body.replace(title_from, title_to)
        self.path().write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')

    def warns(self):
        return [w for w in validate_spec.validate_storyline(self.path())['warnings'] if 'PAT-STR-005' in w]

    def test_complete_audit_is_quiet(self):
        self.set_storyline(self.audit())
        self.assertEqual(self.warns(), [])

    def test_missing_audit_warns_for_decision_only(self):
        self.set_storyline(None)
        self.assertTrue(any('no `decision_audit`' in w for w in self.warns()))
        self.set_brief(action_contract={'objective': 'shared_understanding'})
        self.assertEqual(self.warns(), [])

    def test_missing_parts_and_placement(self):
        a = self.audit()
        del a['flip_point']
        a['constraints'][0]['placement'] = 'drop'
        a['range']['placement'] = 'slide'
        self.set_storyline(a)
        w = self.warns()
        self.assertTrue(any('has no flip_point' in x for x in w))
        self.assertTrue(any('constraints[0]' in x and 'drop_reason' in x for x in w))
        self.assertTrue(any('range' in x and '`placement` must be one of' in x for x in w))
        a['constraints'][0]['drop_reason'] = self.TEXTS[1]
        a['range']['placement'] = 'main'
        a['flip_point'] = {'input': self.TEXTS[2], 'open_question': True, 'placement': 'appendix'}
        self.set_storyline(a)
        self.assertEqual(self.warns(), [])

    def test_numbers_are_traced(self):
        a = self.audit()
        del a['flip_point']['basis']
        a['strongest_alternative']['value'] = self.ALTERNATIVE[1] * 1.5
        self.set_storyline(a)
        w = self.warns()
        self.assertTrue(any('flip_point' in x and 'no `source_cell_ref` or `basis`' in x for x in w))
        self.assertTrue(any('strongest_alternative' in x and 'does not match source' in x for x in w))
        a['flip_point']['open_question'] = True
        a['strongest_alternative']['value'] = self.ALTERNATIVE[1]
        self.set_storyline(a)
        self.assertEqual(self.warns(), [])

    def test_flip_point_without_value(self):
        a = self.audit()
        del a['flip_point']['value']
        self.set_storyline(a)
        self.assertTrue(any('`flip_point` has no `value`' in x for x in self.warns()))

    def test_range_order(self):
        low, base, high = self.RANGE_OK
        self.set_storyline(self.audit((low, high, base)))
        self.assertTrue(any('low <= base <= high' in x for x in self.warns()))

    def test_title_states_the_high_case(self):
        self.set_storyline(self.audit(self.RANGE_EDGE))
        w = self.warns()
        self.assertTrue(any(x.startswith(self.EDGE_SLIDE) and 'high case' in x for x in w), w)
        self.set_storyline(self.audit(self.RANGE_EDGE), self.TITLE_OLD, self.TITLE_NEW)
        self.assertEqual(self.warns(), [])

    def test_gates(self):
        a = self.audit()
        a['gates'] = a['gates'][:1]
        del a['gates'][0]['response']
        self.set_storyline(a)
        w = self.warns()
        self.assertTrue(any('1 decision gate(s)' in x for x in w))
        self.assertTrue(any('gates[0]' in x and 'missing response' in x for x in w))

    def test_gate_placement(self):
        a = self.audit()
        a['gates'][0]['placement'] = 'main'
        self.set_storyline(a)
        self.assertTrue(any('gates[0]' in x and 'gates_placement: closing' in x for x in self.warns()))
        a['gates_placement'] = 'closing'
        self.set_storyline(a)
        w = self.warns()
        self.assertTrue(any("owner's choice" in x for x in w))
        self.assertTrue(any('gates[1]' in x and 'set `placement: main`' in x for x in w))
        a['owner_choice'] = True
        a['gates'][1]['placement'] = 'main'
        self.set_storyline(a)
        self.assertEqual(self.warns(), [])


class DecisionAuditVi(DecisionAudit):
    """PAT-STR-005 on the Vietnamese benchmark."""
    RUN = ROOT / '50_evals/runs/bench_vi_bep_giao_do_an'
    ALTERNATIVE = ('Thuê thêm một ca bếp', 480, 'refund_cost.csv!R3C2')
    RANGE_OK = (1.5, 1.8, 2.1)          # slide 3 states 1,8 tỷ, the base
    RANGE_EDGE = (1.2, 1.5, 1.8)
    TITLE_OLD, TITLE_NEW = 'tốn 1,8 tỷ', 'tốn tối đa 1,8 tỷ'
    EDGE_SLIDE = 'Storyline Slide 3'
    TEXTS = ('Bếp chỉ thêm được một trạm', 'Năng lực giờ đỉnh tăng chậm hơn', 'Số đơn mỗi 15 phút giờ đỉnh', 'Tỷ lệ giao trễ giờ đỉnh',
             'Sau một tháng', 'Quay lại lịch ăn ca cũ', 'Chi phí hoàn tiền mỗi quý', 'Xem lại năng lực bếp')


class AuditOnSlides(CoffeeWorkspace, unittest.TestCase):
    """D-130 / PAT-STR-005: findings placed in the main deck or the appendix reach the slides (EN)."""
    RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'
    GATE_SLIDE, RANGE_SLIDE = 'slide_15', 'slide_04'

    def warns(self, spec):
        return [w for w in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'PAT-STR-005' in w]

    def contract(self, spec, slide_id):
        return next(s for s in spec['slides'] + spec['appendix_slides'] if s['slide_id'] == slide_id)['claim_evidence_contract']

    def edit_audit(self, fn):
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fn(fm['decision_audit'])
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')

    def test_benchmark_is_quiet(self):
        res = validate_spec.validate_slide_spec_dict(self.spec(), 't', self.work)
        self.assertEqual([w for w in res['warnings'] if 'PAT-STR-005' in w or 'audit_refs' in w], [])
        self.assertIn('audit_on_slides', res['machine_checks'])

    def test_lost_gates_warn_once_and_skip_open_questions(self):
        spec = self.spec()
        self.contract(spec, self.GATE_SLIDE).pop('audit_refs')
        w = self.warns(spec)
        self.assertEqual(len(w), 1, w)
        for name in ('flip_point', 'gates[0]', 'gates[1]'):
            self.assertIn(name, w[0])
        self.edit_audit(lambda a: (a['flip_point'].update(open_question=True), [g.update(placement='drop', drop_reason='x') for g in a['gates']]))
        self.assertFalse([x for x in self.warns(spec) if 'flip_point' in x or 'gates' in x])

    def test_wrong_part_of_the_deck(self):
        self.edit_audit(lambda a: a['range'].update(placement='appendix'))
        w = self.warns(self.spec())
        self.assertTrue(any('decision_audit.range' in x and f'only {self.RANGE_SLIDE} shows it' in x for x in w), w)

    def test_number_must_be_on_the_slide(self):
        self.edit_audit(lambda a: a['gates'][0].update(threshold=777))
        w = self.warns(self.spec())
        self.assertTrue(any('decision_audit.gates[0]' in x and 'shows none of its numbers (777)' in x for x in w), w)
        spec = self.spec()  # the speaker notes do not count
        slide = next(s for s in spec['appendix_slides'] if s['slide_id'] == self.GATE_SLIDE)
        slide['progressive_reveal'] = {'enabled': True, 'standalone_self_sufficient_verified': True, 'reveal_steps': [
            {'step_number': 1, 'visible_panel_ids': [], 'visible_series_roles': [], 'show_annotations': True, 'show_recommendation_callout': True, 'speaker_notes': '777'}]}
        self.assertTrue(any('gates[0]' in x for x in self.warns(spec)))

    def test_unknown_ref(self):
        spec = self.spec()
        self.contract(spec, self.RANGE_SLIDE)['audit_refs'].append('gates[7]')
        self.assertTrue(any("'gates[7]' is no finding" in x for x in self.warns(spec)))

    def test_shared_understanding_is_skipped(self):
        spec = self.spec()
        self.contract(spec, self.GATE_SLIDE).pop('audit_refs')
        self.set_brief(action_contract={'objective': 'shared_understanding'})
        self.assertEqual(self.warns(spec), [])


class AuditOnSlidesVi(AuditOnSlides):
    """D-130 on the Vietnamese benchmark (decimal commas, live deck)."""
    RUN = ROOT / '50_evals/runs/bench_vi_bep_giao_do_an'
    GATE_SLIDE, RANGE_SLIDE = 'slide_06', 'slide_03'


class AuditNumbers(unittest.TestCase):
    def test_shown_number_rules(self):
        def slide(text):
            return {'word_jobs': {'annotations': [{'text': text}]}}
        shows = validate_spec.slide_shows_number
        self.assertTrue(shows(slide('Recovers $2.4M'), 2.4, 'en'))
        self.assertTrue(shows(slide('Tốn 1,8 tỷ đồng'), 1800, 'vi'))
        self.assertTrue(shows(slide('Move $12M'), -12, 'en'))
        self.assertFalse(shows(slide('Two drinks, 2 weeks'), 2.4, 'en'))
        self.assertFalse(shows(slide('0 stores'), 0.4, 'en'))
        self.assertTrue(shows(slide('Below 0%'), 0, 'en'))

    def test_csv_cells_are_not_joined(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'a.csv').write_text('hour,now,new\n14:00,40,24\n15:00,"1,234",7\n', encoding='utf-8')
            Path(d, 'b.csv').write_text('a;b\n72,3;5\n', encoding='utf-8')
            found = validate_spec.input_numbers(Path(d))
        for n in (24.0, 40.0, 1234.0, 7.0, 72.3):
            self.assertIn(n, found)
        self.assertNotIn(40.24, found)


class CompileWorkspace(CoffeeWorkspace):
    """Edits to the brief, the storyline and the slides of a deck built from a finished analysis (D-131)."""

    def edit(self, name, fn):
        path = self.work / 'artifacts' / name
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fn(fm)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')

    def brief(self, fn):
        self.edit('context_brief.md', fn)

    def story(self, fn):
        self.edit('storyline.md', fn)

    def unit(self, fm, name):
        return next(u for u in fm['decision_units'] if u['id'] == name)

    def mapped(self, fm, name):
        return next(m for m in fm['unit_map'] if m['unit'] == name)

    def warns(self, gate, spec=None):
        art = self.work / 'artifacts'
        res = {'G1': lambda: validate_spec.validate_context_brief(art / 'context_brief.md'),
               'G2': lambda: validate_spec.validate_storyline(art / 'storyline.md'),
               'G4': lambda: validate_spec.validate_slide_spec_dict(spec or self.spec(), 't', self.work)}[gate]()
        return [w for w in res['warnings'] if 'PRIN-AI-005' in w]

    def slide(self, spec, n):
        return next(s for s in spec['slides'] + spec['appendix_slides'] if s['slide_number'] == n)


class CompileVi(CompileWorkspace, unittest.TestCase):
    """D-131 / PRIN-AI-005 on the compile benchmark: the source says 1,5 tỷ đồng, its own table 4,4 - 3,2 = 1,2."""
    RUN = ROOT / '50_evals/runs/bench_vi_xe_dien_compile'

    def test_benchmark_is_quiet(self):
        for gate in ('G1', 'G2', 'G4'):
            self.assertEqual(self.warns(gate), [], gate)
        res = validate_spec.validate_slide_spec_dict(self.spec(), 't', self.work)
        self.assertIn('compile_fidelity', res['machine_checks'])

    def test_inventory(self):
        self.brief(lambda f: (self.unit(f, 'answer').update(critical=False), self.unit(f, 'range').update(text='Tuyến dài nhất chạy 140 km mỗi ngày.'),
                              self.unit(f, 'battery').update(kind='caveat'), self.unit(f, 'drivers').update(source_location='source_report.md!Không có'),
                              self.unit(f, 'cost_gate').pop('critical')))
        w = self.warns('G1')
        for part in ('no unit of `kind: answer`', "the text of 'range' is not in", "found 'caveat'", 'was not uniquely resolved', 'missing critical (true or false)'):
            self.assertTrue(any(part in x for x in w), (part, w))
        self.brief(lambda f: f.pop('decision_units'))
        self.assertTrue(any('needs `decision_units[]`' in x for x in self.warns('G1')))

    def test_entry(self):
        self.brief(lambda f: f.update(entry='greenfield'))
        self.assertTrue(any('without `entry: compile`' in x for x in self.warns('G1')))
        self.assertEqual(self.warns('G2') + self.warns('G4'), [])
        self.brief(lambda f: f.update(entry='restyle'))
        self.assertTrue(any("found 'restyle'" in x for x in self.warns('G1')))

    def test_a_deck_or_an_unread_format_is_named(self):
        for name in ('old.pptx', 'report.docx'):
            (self.work / 'inputs' / name).write_bytes(b'x')
        self.brief(lambda f: (f['source_inputs'].append({'path': 'inputs/old.pptx', 'type': 'document', 'verified': True}),
                              self.unit(f, 'range').update(source_location='report.docx!Khả năng vận hành')))
        w = self.warns('G1')
        self.assertEqual(len(w), 2, w)
        self.assertTrue(any('old.pptx' in x and 'not supported' in x for x in w))
        self.assertTrue(any('1 of 10 units' in x and 'by eye' in x for x in w))

    def test_critical_unit_needs_a_slide_or_consent(self):
        self.story(lambda f: f['unit_map'].remove(self.mapped(f, 'price_condition')))
        w = self.warns('G2')
        self.assertEqual(len(w), 1, w)
        self.assertIn('price_condition', w[0])
        self.story(lambda f: f['unit_map'].append({'unit': 'price_condition', 'omitted': True, 'reason': 'x'}))
        self.assertTrue(any("consent" in x for x in self.warns('G2')))
        self.story(lambda f: self.mapped(f, 'price_condition').update(owner_approved=True))
        self.assertEqual(self.warns('G2'), [])
        self.story(lambda f: (self.mapped(f, 'range').update(slides=[9]), f['unit_map'].append({'unit': 'nope', 'slides': [1]})))
        w = self.warns('G2')
        self.assertTrue(any('slide 9' in x for x in w) and any("'nope' is no unit" in x for x in w), w)

    def test_correction_record(self):
        self.story(lambda f: f['corrections'][0].update(affected_slides=[5]))
        self.assertTrue(any('slide 3 carries a unit' in x for x in self.warns('G2')))
        self.story(lambda f: (f['corrections'][0].update(old='5 tỷ đồng', affected_slides=[3]), f['corrections'][0].pop('evidence')))
        w = self.warns('G2')
        self.assertTrue(any('missing evidence' in x for x in w), w)
        self.assertTrue(any("'5 tỷ đồng' is not in" in x for x in w), w)  # 1,5 tỷ đồng does not hold "5 tỷ đồng"

    def test_numbers_are_kept(self):
        self.story(lambda f: f.pop('corrections'))  # a change nobody logged
        w = self.warns('G4')
        self.assertEqual(len(w), 1, w)
        self.assertIn("'saving'", w[0])
        self.assertIn('1,5', w[0])

    def test_stale_value_in_a_title(self):
        spec = self.spec()
        title = self.slide(spec, 3)['word_jobs']['takeaway_title']
        title['text'] = title['text'].replace('1,2', '1,5')
        self.assertTrue(any('still states 1,5' in x for x in self.warns('G4', spec)))

    def test_hedge_is_kept(self):
        spec = self.spec()
        self.slide(spec, 3)['word_jobs']['reading_note'] = 'Chi phí thay pin sau năm thứ bảy chưa tính vào biểu đồ.'
        w = self.warns('G4', spec)
        self.assertEqual(len(w), 1, w)
        self.assertIn("'battery'", w[0])

    def test_rounded_number_stays_rounded(self):
        self.brief(lambda f: self.unit(f, 'range').update(text='Tuyến dài nhất chạy xấp xỉ 132 km mỗi ngày.'))
        w = self.warns('G4')
        self.assertEqual(len(w), 1, w)
        self.assertIn('states it as exact', w[0])
        spec = self.spec()
        self.slide(spec, 2)['word_jobs']['annotations'][0]['text'] = 'Tuyến dài nhất là Thủ Đức với xấp xỉ 132 km mỗi ngày.'
        self.assertEqual(self.warns('G4', spec), [])

    def test_stamp_needs_an_approved_artifact(self):
        """Run 5: a G2 stamp went onto a draft after a shell error."""
        path = self.work / 'artifacts/storyline.md'
        self.story(lambda f: f.update(checkpoint_g2_status='draft'))
        with self.assertRaises(ValueError):
            validate_spec.stamp_approval(path, 'G2', 'Owner')
        import deckctl
        self.assertEqual(deckctl.cmd_stamp(path, 'G2', 'Owner'), 1)
        self.story(lambda f: f.update(checkpoint_g2_status='approved'))
        validate_spec.stamp_approval(path, 'G2', 'Owner')

    def test_malformed_fields_do_not_crash(self):
        self.story(lambda f: (self.mapped(f, 'range').update(slides=2), f.update(corrections={'old': 'x'})))
        self.assertTrue(any('`corrections` must be a list' in x for x in self.warns('G2')))
        self.warns('G4')
        self.story(lambda f: f.update(corrections=5))
        self.warns('G4')
        self.story(lambda f: f.update(unit_map='none', corrections=[None, 'x']))
        self.warns('G4')
        self.assertTrue(any('critical units with no slide' in x for x in self.warns('G2')))
        self.brief(lambda f: f.update(decision_units=['x', {'id': 'a'}]))
        for gate in ('G1', 'G2', 'G4'):
            self.warns(gate)

    def test_source_figures_keep_an_exhibit(self):
        """Run 5 §5.7 (D-134): a unit the source shows in a figure is not left as text without the owner's reason."""
        def figure_warns(spec=None):
            return [w for w in self.warns('G4', spec) if 'D-134' in w]
        self.brief(lambda f: [self.unit(f, n).update(source_figure=f'Hình {i}: {n}, cột') for i, n in enumerate(('price_condition', 'saving', 'cost_gate'), 1)])
        self.assertEqual(self.warns('G1'), [])
        self.assertEqual(figure_warns(), [])           # a chart, or a table, on a mapped slide
        self.assertIn('compile_figures', validate_spec.validate_slide_spec_dict(self.spec(), 't', self.work)['machine_checks'])
        self.brief(lambda f: self.unit(f, 'answer').update(source_figure='Hình 4: chi phí mỗi km theo tuyến, cột'))
        w = figure_warns()
        self.assertEqual(len(w), 1, w)
        self.assertIn("decision_units 'answer'", w[0])
        self.assertIn('Hình 4', w[0])
        spec = self.spec()
        self.slide(spec, 5)['claim_evidence_contract']['source_figure_dropped'] = 'Chủ dự án không có số liệu của Hình 4.'
        self.assertEqual(figure_warns(spec), [])
        self.story(lambda f: self.mapped(f, 'answer').update(slides=[9]))   # no such slide: the fidelity check names it
        self.assertEqual(figure_warns(), [])
        self.brief(lambda f: self.unit(f, 'answer').update(source_figure=['Hình 4']))
        self.assertTrue(any('`source_figure` names the source' in x for x in self.warns('G1')))
        self.brief(lambda f: self.unit(f, 'answer').update(source_figure=' '))
        self.assertTrue(any('`source_figure` names the source' in x for x in self.warns('G1')))


class CompileEn(CompileWorkspace, unittest.TestCase):
    """D-131 in English: the coffee benchmark with a finished analysis beside it."""
    RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'
    SOURCE = '# Review\n\n## Answer\n\nFilling 22 roles and refreshing two drinks may recover **$2.4M** of sales.\n\n## Staffing\n\nStores end the year 25 baristas short.\n'

    def setUp(self):
        super().setUp()
        (self.work / 'inputs/analysis.md').write_text(self.SOURCE, encoding='utf-8')
        self.brief(lambda f: f.update(entry='compile', decision_units=[
            {'id': 'answer', 'kind': 'answer', 'critical': True, 'source_location': 'analysis.md!Answer',
             'text': 'Filling 22 roles and refreshing two drinks may recover $2.4M of sales.'},
            {'id': 'gap', 'kind': 'claim', 'critical': True, 'source_location': 'analysis.md!Staffing', 'text': 'Stores end the year 25 baristas short.'}]))
        self.story(lambda f: f.update(unit_map=[{'unit': 'answer', 'slides': [4]}, {'unit': 'gap', 'slides': [3]}], corrections=[
            {'location': 'analysis.md!Staffing', 'old': '25 baristas', 'new': '22 baristas', 'evidence': 'roles.csv: 420 - 398 = 22', 'affected_slides': [3]}]))

    def hedge_title(self):
        path = self.work / 'artifacts/storyline.md'
        path.write_text(path.read_text(encoding='utf-8').replace('to recover $2.4M', 'that may recover $2.4M'), encoding='utf-8')
        spec = self.spec()
        title = self.slide(spec, 4)['word_jobs']['takeaway_title']
        title['text'] = title['text'].replace('to recover $2.4M', 'that may recover $2.4M')
        return spec

    def test_hedged_answer(self):
        self.assertEqual(self.warns('G1'), [])
        self.assertTrue(any('hedges its answer' in x for x in self.warns('G2')))
        self.assertTrue(any("'answer'" in x and 'uncertainty' in x for x in self.warns('G4')))
        spec = self.hedge_title()
        self.assertEqual(self.warns('G2'), [])
        self.assertEqual(self.warns('G4', spec), [])

    def test_numbers_are_kept(self):
        spec = self.hedge_title()
        self.story(lambda f: f.pop('corrections'))
        w = self.warns('G4', spec)
        self.assertEqual(len(w), 1, w)
        self.assertIn("'gap'", w[0])
        self.assertIn('25', w[0])


class CompileText(unittest.TestCase):
    """The word and number rules behind the PRIN-AI-005 checks."""

    def test_hedges(self):
        for text in ('Sales may fall', 'It is unclear why', 'between 40 and 60 stores', 'a range of 3 to 5', 'Chi phí có thể tăng', 'khoảng 40 xe', 'chưa rõ'):
            self.assertTrue(validate_spec.has_hedge(text), text)
        for text in ('Sales fell in May 2026', 'From January to May', 'trips between stores', 'the driving range is 160 km', 'khoảng cách hai kho', 'Sales fell'):
            self.assertFalse(validate_spec.has_hedge(text), text)

    def test_finished_analysis_hedges(self):
        """D-132: sentences from the run 4 poster (ANU Poll 58) and their Vietnamese counterparts."""
        kinds = validate_spec.hedge_kinds
        for text, want in (
            ('Renters appear somewhat more likely than mortgagors to be in stress.', {'claim'}),
            ('Self-interest appears as a consistent renter premium: ≈ +17 pp.', {'claim', 'approx'}),
            ('Support is high (around 50–70%) across parties.', {'approx'}),
            ('In the lowest quintile, around half are in stress.', {'approx'}),
            ('Greens vs Coalition ≈ +20 pp (95% CI ~11–28).', {'approx'}),
            ('Policies that may slow future price growth are politically sensitive.', {'claim'}),
            ('The data suggests a weaker link among owners.', {'claim'}),
            ('Chi phí có vẻ cao hơn ở tuyến dài.', {'claim'}),
            ('Tiết kiệm xấp xỉ 1,2 tỷ đồng mỗi năm.', {'approx'}),
            ('Gần một nửa số hộ thuê nhà gặp khó khăn.', {'approx'}),
            ('Renters are more likely to be in stress than mortgagors.', set()),
            ('Views of Australians about housing in January 2024.', set()),
            ('Stores around the country lost sales.', set()),
            ('Khoảng cách giữa hai kho là 12 km.', set()),
            ('Xe chạy gần kho trung tâm.', set()),
        ):
            self.assertEqual(kinds(text), want, text)

    def test_rounded_source_matches_a_precise_slide(self):
        """Run 5: the poster rounds 38.3 to 38 and 57.8 to 58; the slide shows the table's value."""
        def slide(text):
            return {'word_jobs': {'annotations': [{'text': text}]}}
        shows = validate_spec.slide_shows_token
        self.assertTrue(shows(slide('Q2 renters 38.3'), '38', 'en'))
        self.assertTrue(shows(slide('Q1 renters 57.8'), '58', 'en'))
        self.assertTrue(shows(slide('Tiết kiệm 1,24 tỷ'), '1,2', 'vi'))
        self.assertFalse(shows(slide('Q2 renters 38.7'), '38', 'en'))
        self.assertFalse(shows(slide('Tiết kiệm 1,26 tỷ'), '1,2', 'vi'))

    def test_non_significance_is_uncertainty_on_the_slide(self):
        """Run 4 and run 5: 'appear somewhat more likely, but not significant' is kept by a slide that says not significant."""
        brief = {'decision_units': [{'id': 'gap', 'kind': 'condition', 'critical': True,
                                     'text': 'Renters appear somewhat more likely than mortgagors to be in stress, but the gap is not significant.'}]}
        story = {'unit_map': [{'unit': 'gap', 'slides': [1]}]}
        for text, warns in (('The renter gap is not statistically significant.', 0), ('Renters vs mortgagors: +2 pp, n.s.', 0),
                            ('Chênh lệch không có ý nghĩa thống kê.', 0), ('Renters and mortgagors face similar stress.', 1)):
            slides = [{'slide_number': 1, 'word_jobs': {'annotations': [{'text': text}]}}]
            self.assertEqual(len(validate_spec.compile_fidelity_warnings(brief, story, slides, 'en')), warns, text)

    def test_null_results_are_uncertainty_on_the_slide(self):
        """Run 6 (D-140): 'crosses zero' and 'null' were not read as uncertainty; the opposite must still warn."""
        says = validate_spec.states_non_significance
        for text in ('Renter vs Mortgagor (+2.6 pp) crosses zero.', 'Its 95% interval includes zero.', 'Both estimates are null.', 'CI overlaps 0',
                     'A null result for tenure', 'Null pairs cross 0 pp', 'There is no gap and the interval crosses zero',
                     'Khoảng tin cậy 95% chứa 0', 'Khoảng tin cậy cắt mốc 0', 'KTC 95% đi qua số không'):
            self.assertTrue(says(text), text)
        for text in ('The interval does not cross zero.', "The gap doesn't include zero", 'No interval crosses zero', 'None of the gaps is null',
                     'Every renter gap excludes zero', 'The axis includes zero', 'The result is not null', 'The contract is null and void',
                     'We reject the null hypothesis', 'Support spans 0.5 to 0.9', 'It includes 0% loans', 'Khoảng tin cậy không chứa 0',
                     'Chi phí không đổi'):
            self.assertFalse(says(text), text)
        brief = {'decision_units': [{'id': 'gap', 'kind': 'condition', 'critical': True, 'text': 'Renters appear somewhat more likely to be in stress.'}]}
        story = {'unit_map': [{'unit': 'gap', 'slides': [1]}]}
        for text, warns in (('Renter vs Mortgagor crosses zero.', 0), ('The renter gap does not cross zero.', 1)):
            slides = [{'slide_number': 1, 'word_jobs': {'annotations': [{'text': text}]}}]
            self.assertEqual(len(validate_spec.compile_fidelity_warnings(brief, story, slides, 'en')), warns, text)
        self.assertEqual(validate_spec.hedge_kinds('The interval crosses zero.'), set())

    def test_quantities(self):
        for text, want in (('Q3 2026: 1,5 tỷ, 3 options, 8%', ['1,5', '8']), ('12:00 ngày 01/03/2027, 40 đơn', ['40']), ('$2.4M from 22 roles', ['2.4', '22'])):
            self.assertEqual(validate_spec.unit_quantities(text), want, text)

    def test_whole_numbers_only(self):
        self.assertFalse(validate_spec.text_holds('tiết kiệm 1,5 tỷ', '5 tỷ'))
        self.assertEqual(validate_spec.whole_part_re('5 tỷ').sub('6 tỷ', '1,5 tỷ và 5 tỷ.'), '1,5 tỷ và 6 tỷ.')

    def test_source_number_styles(self):
        def slide(text):
            return {'word_jobs': {'annotations': [{'text': text}]}}
        shows = validate_spec.slide_shows_token
        self.assertTrue(shows(slide('Save 1.2 billion'), '1,2', 'en'))   # a Vietnamese source, an English deck
        self.assertFalse(shows(slide('Save 12 billion'), '1,2', 'en'))
        self.assertTrue(shows(slide('Giá 4.000 đồng'), '4.000', 'vi'))
        self.assertTrue(shows(slide('Giá 4.000 đồng'), '4,000', 'vi'))


class PanelFindings(CoffeeWorkspace, unittest.TestCase):
    """D-075 / PAT-DSN-001 §3: a one-line finding heads each panel of a two-sided slide; short text only off live."""

    def slide(self, spec):
        return next(sl for sl in spec['slides'] if sl['slide_id'] == 'slide_03')

    def errors(self, spec):
        return ' '.join(e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['errors'] if 'D-075' in e)

    def test_benchmark_passes(self):
        self.assertEqual(self.errors(self.spec()), '')

    def test_checks(self):
        spec = self.spec()
        left, right = self.slide(spec)['visual_spec']['panels']
        right.pop('panel_headline')
        right.pop('panel_text')
        self.assertIn('both panels carry a `panel_headline` or neither', self.errors(spec))
        spec = self.spec()
        left = self.slide(spec)['visual_spec']['panels'][0]
        left['panel_headline']['text'] = 'Stores end the year thirty staff below the plan they set'
        self.assertIn('must fit one line', self.errors(spec))
        left['panel_headline']['text'] = self.slide(spec)['word_jobs']['takeaway_title']['text']
        self.assertIn('repeats the takeaway title', self.errors(spec))
        spec = self.spec()
        spec['deck_meta']['delivery_mode'] = 'live'
        self.assertIn('`panel_text` is for standalone or hybrid decks', self.errors(spec))
        spec = self.spec()
        self.slide(spec)['word_jobs']['annotations'] = [{'text': 'Baristas are most of the gap.', 'target_panel_id': 'panel_roles', 'anchor_data_point': '-'}]
        self.assertIn('carries a headline, so this card repeats it', self.errors(spec))
        spec = self.spec()
        panel = self.slide(spec)['visual_spec']['panels'][1]
        panel.pop('panel_headline')
        self.assertIn('`panel_text` needs a `panel_headline`', self.errors(spec))

    def test_pptx_draws_findings_and_aligns_titles(self):
        from pptx import Presentation

        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd.pptx')
        shapes = list(content_slides(deck)[2].shapes)
        heads = [sh for sh in shapes if sh.name == 'pai:panel_headline']
        texts = [sh for sh in shapes if sh.name == 'pai:panel_text']
        titles = [sh for sh in shapes if sh.name == 'pai:panel_title']
        self.assertEqual((len(heads), len(texts), len(titles)), (2, 2, 2))
        self.assertEqual(titles[0].top, titles[1].top, 'chart titles line up under findings of different length')
        self.assertTrue(all(h.top < t.top for h, t in zip(heads, titles)))
        run = titles[0].text_frame.paragraphs[0]  # the title style sits on the paragraph
        self.assertFalse(run.font.bold)
        self.assertEqual(str(run.font.color.rgb), spec['deck_meta']['theme_palette'].get('text_muted_hex', '#6B7280').lstrip('#').upper())
        self.assertFalse([sh for sh in shapes if 'Baristas make up' in (sh.text_frame.text if sh.has_text_frame else '') and sh.name != 'pai:panel_headline'])
        spec['deck_meta']['delivery_mode'] = 'live'
        deck = pptx_renderer.compile_pptx(spec, self.work / 'live.pptx')
        names = [sh.name for sh in content_slides(deck)[2].shapes]
        self.assertIn('pai:panel_headline', names)
        self.assertNotIn('pai:panel_text', names)

    def test_html_findings_row(self):
        page = html_renderer.compile_html(self.spec(), self.work / 'o.html').read_text(encoding='utf-8')
        page = re.search(r'<section class="slide[^"]*" id="slide_03".*?</section>', page, re.S).group(0)  # slide 4 has findings too
        self.assertIn('panels-zone panels-count-2 has-findings', page)
        self.assertEqual(page.count('class="panel-headline"'), 2)
        self.assertEqual(page.count('class="panel-title panel-title-quiet"'), 2)


class SlideFooter(CoffeeWorkspace, unittest.TestCase):
    """D-075: slide number bottom right, the short deck name before it off live, nothing on dividers."""

    def test_footer_text(self):
        meta = {'delivery_mode': 'standalone', 'deck_language': 'en', 'footer_label': 'FY2026 plan'}
        plot = {'slide_number': 3, 'layout_spec': {'layout_type': 'one_sided_right_text'}}
        self.assertEqual(pptx_renderer.slide_footer_text(plot, 2, 5, meta), 'FY2026 plan · 3')
        self.assertEqual(pptx_renderer.slide_footer_text(plot, 2, 5, {**meta, 'delivery_mode': 'live'}), '3')
        self.assertEqual(pptx_renderer.slide_footer_text({'layout_spec': {'layout_type': 'section_divider'}}, 1, 5, meta), '')
        self.assertEqual(pptx_renderer.slide_footer_text(plot, 6, 5, {**meta, 'deck_language': 'vi'}), 'Phụ lục 2')

    def test_label_checks(self):
        def errs(spec):
            res = validate_spec.validate_slide_spec_dict(spec, 't', self.work)
            return ' '.join(e for e in res['errors'] + res['warnings'] if 'footer_label' in e)
        spec = self.spec()
        self.assertEqual(errs(spec), '')
        spec['deck_meta']['footer_label'] = 'Copperleaf FY2026 menu and staffing plan'
        self.assertIn('keep the deck name short', errs(spec))
        spec['deck_meta']['footer_label'] = '[Deck name]'
        self.assertIn('bracketed placeholder', errs(spec))
        spec['deck_meta'].update(footer_label='Staffing plan', delivery_mode='live')
        self.assertIn('slide number only', errs(spec))

    def test_pptx_and_html_footer(self):
        from pptx import Presentation

        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd.pptx')
        slides = content_slides(deck)
        n_main = len(spec['slides'])
        for i, sl in enumerate(slides):
            foot = [sh for sh in sl.shapes if sh.name == 'pai:slide_footer']
            self.assertEqual(len(foot), 1, f'slide {i + 1}')
            src = [sh for sh in sl.shapes if sh.name == 'pai:source_footnote']
            if src:
                self.assertLessEqual(src[0].left + src[0].width, foot[0].left, f'slide {i + 1}: source runs under the number')
        self.assertEqual([sh for sh in slides[2].shapes if sh.name == 'pai:slide_footer'][0].text_frame.text,
                         f"{spec['deck_meta']['footer_label']} · 3")
        self.assertEqual([sh for sh in slides[n_main].shapes if sh.name == 'pai:slide_footer'][0].text_frame.text, 'Appendix 1')
        page = html_renderer.compile_html(spec, self.work / 'o.html').read_text(encoding='utf-8')
        self.assertIn(f'<span class="slide-counter">{spec["deck_meta"]["footer_label"]} · 3</span>', page)
        self.assertIn('data-counter="Slide 3 / 4"', page)  # the HUD keeps its navigation count


class ExecutiveSummary(CoffeeWorkspace, unittest.TestCase):
    """D-075 / PAT-STR-004 / PRIN-STR-004: answer-first summary slide, its points and the storyline sections."""
    RUN = ROOT / '50_evals/runs/bench_vi_briefing_no_ask'

    def issues(self, spec, kind='errors'):
        return ' '.join(e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)[kind] if 'D-075' in e)

    def set_story(self, **fields):
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm.update(fields)
        fm['checkpoint_g2_status'] = fm['checkpoint_g3_status'] = 'draft'
        fm.pop('approvals', None)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        return path

    def test_benchmark_is_clean(self):
        res = validate_spec.validate_slide_spec_dict(self.spec(), 't', self.work)
        self.assertEqual([e for e in res['errors'] + res['warnings'] if 'D-075' in e], [])

    def test_points_and_placement(self):
        spec = self.spec()
        summary = spec['slides'][0]
        pts = summary['word_jobs']['summary_points']
        summary['word_jobs']['summary_points'] = pts[:1]
        self.assertIn('has 2–4 points', self.issues(spec))
        spec = self.spec()
        spec['slides'][0]['word_jobs']['summary_points'][0]['evidence_slides'] = [1]
        self.assertIn('does not come after the summary', self.issues(spec))
        spec['slides'][0]['word_jobs']['summary_points'][0]['evidence_slides'] = [9]
        self.assertIn('is not a main-deck slide', self.issues(spec))
        spec = self.spec()
        spec['slides'][0]['word_jobs']['summary_points'][1]['detail'] = 'Câu một. Câu hai.'
        self.assertIn('one supporting sentence', self.issues(spec))
        spec = self.spec()
        spec['slides'][0]['word_jobs']['takeaway_title']['text'] = 'Tóm tắt kết quả khảo sát hội viên năm 2026.'
        self.assertIn('not the label', self.issues(spec))
        spec = self.spec()
        spec['slides'][0]['word_jobs']['recommendation_callout'] = {'text': 'Thống nhất cách đọc chung.'}
        self.assertIn('no callout on the executive summary', self.issues(spec))
        spec = self.spec()
        spec['slides'][0], spec['slides'][1] = spec['slides'][1], spec['slides'][0]
        self.assertIn('is the first slide of the main deck', self.issues(spec))
        spec = self.spec()
        spec['slides'][1]['arc_stage'] = 'summary'
        self.assertIn('`arc_stage: summary` and `layout_type: executive_summary` go together', self.issues(spec))

    def test_storyline_agreement_and_sections(self):
        self.set_story(opening_summary={'enabled': False, 'reason': 'Buổi trình bày trực tiếp.'})
        self.assertIn('`opening_summary.enabled` is False', self.issues(self.spec()))
        self.set_story(opening_summary={'enabled': True, 'reason': 'x'},
                       sections=[{'number': 1, 'claim': 'A.', 'slides': [2, 3]}, {'number': 2, 'claim': 'B.', 'slides': [4]}])
        spec = self.spec()
        self.assertIn('belongs to no section', self.issues(spec))
        self.assertIn('3 summary points for 2 sections', self.issues(spec, 'warnings'))
        self.assertIn('outside section 2', self.issues(spec, 'warnings'))
        path = self.set_story(sections=[{'number': 1, 'claim': 'A.', 'slides': [2]}, {'number': 2, 'claim': 'B.', 'slides': [2, 3]}])
        self.assertIn('each slide belongs to one section', ' '.join(validate_spec.validate_storyline(path)['errors']))
        path = self.set_story(opening_summary={'enabled': True})
        self.assertIn('needs `enabled` (true or false) and a one-line `reason`', ' '.join(validate_spec.validate_storyline(path)['errors']))

    def test_default_on_warning_and_skeptics(self):
        spec = self.spec()
        spec['slides'] = spec['slides'][1:]
        self.set_story(opening_summary=None)
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm.pop('opening_summary', None)
        fm.pop('sections', None)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        self.assertIn('opens with an executive summary by default', self.issues(spec, 'warnings'))
        self.set_brief(audience_map={**(validate_spec.load_context_brief_fm(self.work).get('audience_map') or {}),
                                     'resistance_assessment': 'mapped'})
        self.assertIn('the brief maps resistance', self.issues(self.spec(), 'warnings'))

    def test_renderers_draw_rows(self):
        from pptx import Presentation

        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd.pptx')
        shapes = list(content_slides(deck)[0].shapes)
        names = [sh.name for sh in shapes]
        self.assertEqual(names.count('pai:summary_point'), 3)
        refs = [sh.text_frame.text for sh in shapes if sh.name == 'pai:summary_ref']
        self.assertEqual(refs, ['Slide 2', 'Slide 3', 'Slide 4'])
        point = next(sh for sh in shapes if sh.name == 'pai:summary_point').text_frame.paragraphs[0]
        lead = spec['slides'][0]['word_jobs']['summary_points'][0]['lead']
        self.assertEqual(''.join(r.text for r in point.runs if r.font.bold).replace('\u00a0', ' ').strip(), lead)
        self.assertFalse([sh for sh in shapes if getattr(sh, 'has_chart', False)])
        self.assertEqual(pptx_renderer.evidence_ref_label([4, 3], 'en'), 'Slides 3–4')
        self.assertEqual(pptx_renderer.evidence_ref_label([2, 4], 'en'), 'Slides 2, 4')
        page = html_renderer.compile_html(spec, self.work / 'o.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('class="summary-row"'), 3)
        self.assertIn('<div class="summary-ref">Slide 4</div>', page)


class TitleSlide(CoffeeWorkspace, unittest.TestCase):
    """D-075 (mock-up S2): an unnumbered title slide opens the deck; no drafting text reaches it."""

    def issues(self, spec, kind='errors'):
        return ' '.join(e for e in validate_spec.validate_slide_spec_dict(spec, 't', self.work)[kind] if 'title_slide' in e or 'title slide' in e)

    def test_checks(self):
        spec = self.spec()
        self.assertEqual(self.issues(spec) + self.issues(spec, 'warnings'), '')
        spec['deck_meta']['title_slide']['date'] = '[meeting date]'
        self.assertIn("replace the placeholder '[meeting date]'", self.issues(spec))
        spec = self.spec()
        spec['deck_meta']['title_slide']['title'] = ' '.join(['word'] * 16)
        self.assertIn('keep the deck title to one line', self.issues(spec))
        spec = self.spec()
        spec['deck_meta']['title_slide'].pop('presenter')
        self.assertIn('presenter missing', self.issues(spec, 'warnings'))
        spec = self.spec()
        spec['deck_meta']['title_slide'] = {'enabled': False}
        self.assertIn('needs a one-line `disabled_reason`', self.issues(spec))
        spec['deck_meta'].pop('title_slide')
        self.assertIn('open on a title slide by default', self.issues(spec, 'warnings'))

    def test_pptx_and_html(self):
        from pptx import Presentation
        import render_qa_pngs

        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd.pptx')
        prs = Presentation(str(deck))
        first = prs.slides[0]
        names = [sh.name for sh in first.shapes]
        self.assertIn('pai:deck_title', names)
        self.assertNotIn('pai:slide_footer', names)
        self.assertEqual(first.shapes.title.text_frame.text, spec['deck_meta']['title_slide']['title'])
        meta = next(sh for sh in first.shapes if sh.name == 'pai:title_meta').text_frame.text
        self.assertEqual(meta, 'November 2026 · Store Operations and Finance')
        self.assertEqual(len(prs.slides), 1 + len(spec['slides']) + len(spec['appendix_slides']))
        self.assertEqual([sh for sh in prs.slides[1].shapes if sh.name == 'pai:slide_footer'][0].text_frame.text,
                         f"{spec['deck_meta']['footer_label']} · 1")
        self.assertTrue(render_qa_pngs.opens_on_title_slide(deck))
        spec['deck_meta']['title_slide']['enabled'] = False
        spec['deck_meta']['title_slide']['disabled_reason'] = 'Slides go into a larger board pack.'
        plain = pptx_renderer.compile_pptx(spec, self.work / 'plain.pptx')
        self.assertFalse(render_qa_pngs.opens_on_title_slide(plain))
        self.assertEqual(len(Presentation(str(plain)).slides), len(spec['slides']) + len(spec['appendix_slides']))
        page = html_renderer.compile_html(self.spec(), self.work / 'o.html').read_text(encoding='utf-8')
        self.assertIn('<section class="slide title-slide active" id="title_slide"', page)
        self.assertEqual(page.count('class="slide active"') + page.count('class="slide  active"'), 0)


class EvidenceColumns(CoffeeWorkspace, unittest.TestCase):
    """D-075 / PAT-DSN-001: a decision slide with one recommendation line over 2-3 columns of heading, finding and chart."""

    def slide(self, spec):
        return next(sl for sl in spec['slides'] if sl['slide_id'] == 'slide_04')

    def issues(self, spec, kind='errors'):
        return ' '.join(m for m in validate_spec.validate_slide_spec_dict(spec, 't', self.work)[kind] if 'D-075' in m or 'G4.6' in m or 'PAT-DSN-004' in m)

    def three_columns(self, spec):
        import copy
        panels = self.slide(spec)['visual_spec']['panels']
        extra = copy.deepcopy(panels[1])
        extra['panel_id'] = 'panel_third'
        extra['column_heading'] = 'Third'
        panels.append(extra)
        return panels

    def test_benchmark_passes(self):
        spec = self.spec()
        self.assertEqual(self.slide(spec)['layout_spec']['layout_type'], 'evidence_columns')
        self.assertEqual(self.issues(spec), '')
        self.assertEqual(self.issues(self.three_columns(spec) and spec), '')  # three columns are allowed

    def test_line_and_headings(self):
        spec = self.spec()
        wj = self.slide(spec)['word_jobs']
        line = wj.pop('recommendation_line')
        self.assertIn('need a `word_jobs.recommendation_line`', self.issues(spec))
        wj['recommendation_line'] = {'text': wj['takeaway_title']['text'], 'color_tie_spans': []}
        self.assertIn('repeats the takeaway title', self.issues(spec))
        wj['recommendation_line'] = {**line, 'text': ' '.join(['word'] * 26)}
        self.assertIn('the line must fit', self.issues(spec))
        wj['recommendation_line'] = line
        wj['recommendation_callout'] = {'text': 'Approve the plan today.', 'distinct_from_takeaway_title': True, 'color_tie_spans': []}
        self.assertIn('not a `recommendation_callout`', self.issues(spec))
        spec = self.spec()
        panels = self.slide(spec)['visual_spec']['panels']
        panels[0]['column_heading'] = 'Payoff in dollars per year'
        self.assertIn('`column_heading` is a criterion of at most 3 words', self.issues(spec))
        panels[0].pop('column_heading')
        self.assertIn('needs a `column_heading`', self.issues(spec))
        spec = self.spec()
        panels = self.slide(spec)['visual_spec']['panels']
        panels[0]['panel_headline']['text'] = 'Barista hiring leads on payoff at $1.5M while the menu refresh adds $0.9M on top.'
        self.assertIn('must fit one sentence', self.issues(spec))
        panels[0]['panel_headline']['text'] = 'Hiring leads on payoff, then price changes and the menu refresh.'
        panels[1]['panel_text'] = 'Extra text.'
        self.assertIn('drop `panel_text`', self.issues(spec))

    def test_size_and_family_limits(self):
        spec = self.spec()
        panels = self.slide(spec)['visual_spec']['panels']
        panels.pop()
        self.assertIn('take 2-3 panels', self.issues(spec))
        spec = self.spec()
        panels = self.three_columns(spec)
        panels.append({**panels[0], 'panel_id': 'panel_fourth', 'column_heading': 'Fourth'})
        self.assertIn('take 2-3 panels', self.issues(spec))
        spec = self.spec()
        panels = self.slide(spec)['visual_spec']['panels']
        panels[0]['x_axis']['categories'] = panels[0]['x_axis']['categories'] + ['Seventh option']
        self.assertIn('at most 6 categories', self.issues(spec))
        spec = self.spec()
        panels = self.slide(spec)['visual_spec']['panels']
        panels[0]['series'].append(dict(panels[0]['series'][0], series_name='Second series'))
        panels[0]['series'].append(dict(panels[0]['series'][0], series_name='Third series'))
        self.assertIn('at most 2 series', self.issues(spec))
        spec = self.spec()
        self.slide(spec)['visual_spec']['panels'][0]['chart_family'] = 'stacked_bar_chart'
        self.assertIn('bar, column, line or dot-plot charts only', self.issues(spec))

    def test_notes_must_sit_on_the_chart(self):
        spec = self.spec()
        wj = self.slide(spec)['word_jobs']
        wj['annotations'] = [{'text': 'Hiring costs more up front.', 'target_panel_id': 'panel_payoff', 'anchor_data_point': '-'}]
        self.assertIn('no card strip', self.issues(spec))

    def test_one_colour_per_entity_across_columns(self):
        spec = self.spec()
        panel = self.slide(spec)['visual_spec']['panels'][1]
        point = next(dp for dp in panel['series'][0]['data_points'] if dp['category'] == 'Fill 22 barista roles')
        point['point_color_override_hex'] = '#1F77B4'
        point['point_visual_role_override'] = 'focal_secondary_tier2'
        self.assertIn('PAT-DSN-004', self.issues(spec))

    def test_headline_colour_tie_is_checked(self):
        spec = self.spec()
        panel = self.slide(spec)['visual_spec']['panels'][0]
        panel['panel_headline']['color_tie_spans'][0]['substring'] = 'Not in the headline'
        self.assertIn("not found in `panel_payoff.panel_headline`", self.issues(spec))

    def test_the_fields_belong_to_this_layout(self):
        spec = self.spec()
        other = spec['slides'][1]
        other['word_jobs']['recommendation_line'] = {'text': 'Approve the plan.', 'color_tie_spans': []}
        other['visual_spec']['panels'][0]['column_heading'] = 'Payoff'
        found = self.issues(spec)
        self.assertIn('`recommendation_line` belongs to `evidence_columns` slides', found)
        self.assertIn('`column_heading` belongs to `evidence_columns` slides', found)

    def test_live_decks_reveal_one_column_at_a_time(self):
        spec = self.spec()
        spec['deck_meta']['delivery_mode'] = 'live'
        sl = self.slide(spec)
        sl.pop('panel_text', None)
        self.assertIn('reveal one column at a time', self.issues(spec, 'warnings'))
        sl['progressive_reveal'] = {
            'enabled': True, 'standalone_self_sufficient_verified': True,
            'reveal_steps': [
                {'step_number': 1, 'visible_panel_ids': ['panel_payoff'], 'visible_series_roles': ['context_greyscale', 'focal_primary_tier1', 'focal_secondary_tier2'],
                 'show_annotations': False, 'show_recommendation_callout': True, 'speaker_notes': 'Start with the payoff.'},
                {'step_number': 2, 'visible_panel_ids': ['panel_payoff', 'panel_effort'], 'visible_series_roles': ['context_greyscale', 'focal_primary_tier1', 'focal_secondary_tier2'],
                 'show_annotations': True, 'show_recommendation_callout': True, 'speaker_notes': 'Then the effort.'},
            ],
        }
        self.assertNotIn('reveal one column at a time', self.issues(spec, 'warnings'))
        sl['progressive_reveal']['reveal_steps'][1]['visible_panel_ids'] = ['panel_payoff']
        self.assertIn('reveal one column at a time', self.issues(spec, 'warnings'))

    def test_pptx_stack_per_column(self):
        spec = self.spec()
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd.pptx')
        shapes = list(content_slides(deck)[3].shapes)
        by = lambda name: [sh for sh in shapes if sh.name == name]
        line, = by('pai:recommendation_line')
        heads, finds, titles = by('pai:column_heading'), by('pai:panel_headline'), by('pai:panel_title')
        charts = [sh for sh in shapes if getattr(sh, 'has_chart', False) and sh.has_chart]
        self.assertEqual((len(heads), len(finds), len(titles), len(charts)), (2, 2, 2, 2))
        self.assertEqual(heads[0].top, heads[1].top)
        self.assertEqual(titles[0].top, titles[1].top, 'chart titles line up under findings of different length')
        for h, f, t, c in zip(heads, finds, titles, charts):
            self.assertTrue(h.top < f.top < t.top < c.top)  # heading, finding, chart title, chart, top to bottom
            self.assertGreaterEqual(line.top, c.top + c.height)  # D-076: the recommendation line closes the slide under the columns
        self.assertLessEqual(charts[0].left + charts[0].width, charts[1].left)
        self.assertFalse(by('pai:annotation') or by('pai:callout'))
        self.assertEqual(line.text_frame.text, spec['slides'][3]['word_jobs']['recommendation_line']['text'])

    def test_three_columns_fit_without_overlap(self):
        spec = self.spec()
        self.three_columns(spec)
        deck = pptx_renderer.compile_pptx(spec, self.work / 'd3.pptx')
        shapes = list(content_slides(deck)[3].shapes)
        charts = sorted((sh for sh in shapes if getattr(sh, 'has_chart', False) and sh.has_chart), key=lambda sh: sh.left)
        self.assertEqual(len(charts), 3)
        for a, b in zip(charts, charts[1:]):
            self.assertLessEqual(a.left + a.width, b.left)
        self.assertLessEqual(charts[-1].left + charts[-1].width, 12.73 * 914400 + 1)
        self.assertLessEqual(max(sh.top + sh.height for sh in charts), 6.9 * 914400)  # clear of the source line

    def test_reveal_steps_hide_the_other_columns_but_keep_the_layout(self):
        from pptx import Presentation
        spec = self.spec()
        spec['deck_meta']['delivery_mode'] = 'live'
        self.slide(spec)['progressive_reveal'] = {
            'enabled': True, 'standalone_self_sufficient_verified': True,
            'reveal_steps': [
                {'step_number': 1, 'visible_panel_ids': ['panel_payoff'], 'visible_series_roles': ['context_greyscale', 'focal_primary_tier1', 'focal_secondary_tier2'],
                 'show_annotations': False, 'show_recommendation_callout': False, 'speaker_notes': 'Payoff.'},
                {'step_number': 2, 'visible_panel_ids': ['panel_payoff', 'panel_effort'], 'visible_series_roles': ['context_greyscale', 'focal_primary_tier1', 'focal_secondary_tier2'],
                 'show_annotations': True, 'show_recommendation_callout': True, 'speaker_notes': 'Effort.'},
            ],
        }
        deck = Presentation(str(pptx_renderer.compile_pptx(spec, self.work / 'r.pptx', expand_reveal=True)))
        slides = [sl for sl in deck.slides if any(sh.name == 'pai:column_heading' for sh in sl.shapes)]
        self.assertEqual(len(slides), 2)
        first, second = ([sh for sh in sl.shapes if sh.name == 'pai:column_heading'] for sl in slides)
        self.assertEqual((len(first), len(second)), (1, 2))
        self.assertFalse([sh for sh in slides[0].shapes if sh.name == 'pai:recommendation_line'])
        self.assertEqual(first[0].top, second[0].top)
        self.assertEqual(first[0].left, second[0].left)

    def test_html_columns_and_reveal_hooks(self):
        page = html_renderer.compile_html(self.spec(), self.work / 'o.html').read_text(encoding='utf-8')
        section = re.search(r'<section class="slide[^"]*" id="slide_04".*?</section>', page, re.S).group(0)
        self.assertIn('slide-body layout-evidence_columns', section)
        self.assertEqual(section.count('class="column-heading"'), 2)
        self.assertEqual(section.count('class="panel-headline"'), 2)
        self.assertEqual(section.count('class="rec-line"'), 1)
        self.assertIn('panels-zone panels-count-2 has-findings', section)
        self.assertGreater(section.index('rec-line'), section.index('panels-zone'))  # D-076: under the columns
        self.assertNotIn('ann-card', section)
        self.assertIn(".chart-panel, .panel-finding", page)  # a hidden column hides its heading and finding too
        self.assertIn(".rec-card, .rec-line", page)

    def test_preview_png_draws_the_columns(self):
        out = self.work / 'preview'
        files = html_renderer.export_slide_pngs(self.spec(), out)
        self.assertTrue(any(f.name == 'slide_04.png' for f in files))


class EditorialDesignSystem(unittest.TestCase):
    """D-078-D-080 step 1: fonts, type roles and text colours come from design_tokens.yaml; classic is unchanged."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_design_test_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def spec(self, system='editorial'):
        spec = yaml.safe_load((ROOT / '50_evals/runs/bench_en_coffee_two_tier/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        if system:
            spec['deck_meta']['design_system'] = system
        return spec

    def test_classic_is_the_default_and_unchanged(self):
        meta = {'delivery_mode': 'standalone'}
        self.assertIs(pptx_renderer.type_scale(meta), pptx_renderer.TYPE_SCALES['standalone'])
        self.assertEqual(pptx_renderer.deck_font(meta), 'Arial')
        self.assertEqual(pptx_renderer.title_font(meta), 'Arial')
        spec = self.spec(system=None)
        self.assertIs(pptx_renderer.apply_design_system(spec), spec)

    def test_editorial_roles_fonts_and_five_sizes(self):
        for mode, title, body, chart, small in (('standalone', 24, 12, 10.5, 9), ('live', 28, 16, 13.5, 12)):
            meta = {'delivery_mode': mode, 'design_system': 'editorial'}
            ts = pptx_renderer.type_scale(meta)
            self.assertEqual((ts['takeaway_title'], ts['annotation'], ts['value_tick'], ts['source_footnote']), (title, body, chart, small))
            self.assertEqual(ts['diagram_label'], body)
            sizes = sorted({ts[k] for k in pptx_renderer.design_system(meta)['role_of']}, reverse=True)
            self.assertLessEqual(len(sizes), 5)
            self.assertTrue(all(a - b >= 1.5 for a, b in zip(sizes, sizes[1:])))  # D-029
        meta = {'design_system': 'editorial'}
        self.assertEqual((pptx_renderer.deck_font(meta), pptx_renderer.title_font(meta)), ('Aptos', 'Aptos Display'))
        meta['typography'] = {'font_family': 'Arial'}
        self.assertEqual(pptx_renderer.title_font(meta), 'Arial')  # a brand body face does not pull in Aptos Display

    def test_text_colours_follow_the_tokens_on_a_copy(self):
        spec = self.spec()
        resolved = pptx_renderer.apply_design_system(spec)
        self.assertEqual(resolved['deck_meta']['theme_palette']['text_primary_hex'], '#18202B')
        self.assertEqual(resolved['deck_meta']['theme_palette']['text_muted_hex'], '#586273')
        self.assertEqual(spec['deck_meta']['theme_palette']['text_primary_hex'], '#1F2937')  # digest input untouched

    def test_compiled_deck_uses_the_editorial_title_face_and_ink(self):
        out = pptx_renderer.compile_pptx(self.spec(), self.work / 'out' / 'p.pptx')
        slide = content_slides(out)[0]
        title = next(sh for sh in slide.shapes if sh.name == 'pai:takeaway_title')
        runs = [r for p in title.text_frame.paragraphs for r in p.runs]
        self.assertTrue(all(r.font.name == 'Aptos Display' and r.font.size.pt == 24 for r in runs))
        self.assertIn('18202B', {str(r.font.color.rgb) for r in runs})

    def test_editorial_chrome_in_pptx(self):
        from pptx.util import Emu
        from color_contrast import contrast_ratio
        deck = content_slides(pptx_renderer.compile_pptx(self.spec(), self.work / 'out' / 'p.pptx'))
        s1, s4 = deck[0], deck[3]
        header_rules = [sh for sh in s1.shapes if sh.shape_type == 9 and Emu(sh.top).inches < 1.4 and Emu(sh.width).inches > 10]
        self.assertEqual(header_rules, [])  # space, not a rule, under the header
        ann = next(sh for sh in s1.shapes if sh.name == 'pai:annotation')
        self.assertEqual(ann.fill.type, MSO_FILL.BACKGROUND)
        self.assertTrue(any(sh.name == 'pai:card_rule' for sh in s1.shapes))
        callout = next(sh for sh in s1.shapes if sh.name == 'pai:callout')
        self.assertEqual(callout.text_frame.paragraphs[0].text, 'Implication and action')
        fill = '#' + str(callout.fill.fore_color.rgb)
        self.assertTrue(1.1 <= contrast_ratio(fill, '#FFFFFF') <= 1.13, fill)  # ANTI-DSN-002 floor kept
        bar = next(sh for sh in s4.shapes if sh.name == 'pai:recommendation_bar')
        self.assertEqual(bar.shape_type, 9)  # a hairline, not a filled bar

    def test_classic_chrome_unchanged(self):
        deck = content_slides(pptx_renderer.compile_pptx(self.spec(system=None), self.work / 'out' / 'c.pptx'))
        s1, s4 = deck[0], deck[3]
        callout = next(sh for sh in s1.shapes if sh.name == 'pai:callout')
        self.assertEqual(callout.text_frame.paragraphs[0].text, 'KEY IMPLICATION & ACTION')
        self.assertEqual('#' + str(callout.fill.fore_color.rgb), '#FEE6CE')
        self.assertFalse(any(sh.name == 'pai:card_rule' for sh in s1.shapes))
        self.assertNotEqual(next(sh for sh in s4.shapes if sh.name == 'pai:recommendation_bar').shape_type, 9)

    def test_aptos_width_keeps_every_month_label(self):
        meta = {'design_system': 'editorial'}
        self.assertAlmostEqual(pptx_renderer.font_width_factor(meta), 0.93)
        self.assertEqual(pptx_renderer.font_width_factor({'design_system': 'editorial', 'typography': {'font_family': 'Arial'}}), 1.0)
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        shown, _ = pptx_renderer.fit_category_labels(months, 0.366, 10.5, 'en', 0.93)
        self.assertEqual(shown, months)
        thinned, _ = pptx_renderer.fit_category_labels(months, 0.366, 10.5, 'en')
        self.assertIn('', thinned)  # the Arial estimate would thin them

    def test_editorial_chrome_in_html(self):
        page = html_renderer.compile_html(self.spec(), self.work / 'o.html').read_text(encoding='utf-8')
        self.assertIn('.slide-header { border-bottom: none; }', page)
        self.assertIn('Implication and action', page)
        self.assertNotIn('KEY IMPLICATION', page)
        classic = html_renderer.compile_html(self.spec(system=None), self.work / 'c.html').read_text(encoding='utf-8')
        self.assertNotIn('.slide-header { border-bottom: none; }', classic)
        self.assertIn('KEY IMPLICATION &amp; ACTION', classic)

    def test_editorial_title_slide_and_divider(self):
        from pptx import Presentation
        from pptx.util import Emu
        spec = self.spec()
        div = {'slide_id': 'div_x', 'slide_number': 2, 'arc_stage': 'rising_action',
               'layout_spec': {'layout_type': 'section_divider', 'emphasis': 'key', 'section_number': 2},
               'word_jobs': {'takeaway_title': {'text': 'Barista hiring decides most of the recovery', 'color_tie_spans': []},
                             'section_question': 'How short are stores?', 'source_footnote': ''}}
        spec['slides'] = spec['slides'][:1] + [div]
        prs = Presentation(str(pptx_renderer.compile_pptx(spec, self.work / 'out' / 'p.pptx')))
        title = prs.slides[0]
        names = [sh.name for sh in title.shapes]
        self.assertIn('pai:title_stroke', names)  # CONF-015: one short stroke, no rule
        self.assertFalse(any(sh.shape_type == 9 for sh in title.shapes))
        deck_title = next(sh for sh in title.shapes if sh.name == 'pai:deck_title')
        para = deck_title.text_frame.paragraphs[0]  # set_plain_paragraph styles the paragraph, not the run
        self.assertEqual((para.font.name, para.font.size.pt), ('Aptos Display', 36))
        meta = next(sh for sh in title.shapes if sh.name == 'pai:title_meta')
        self.assertAlmostEqual(Emu(meta.top).inches, 6.35, places=2)
        self.assertIn(' ', meta.text_frame.text)
        self.assertNotIn('·', meta.text_frame.text)
        number = next(sh for sh in prs.slides[2].shapes if sh.name == 'pai:section_number')
        self.assertEqual(number.text_frame.paragraphs[0].font.size.pt, 24 * 5.5)

    def test_classic_title_slide_unchanged(self):
        from pptx import Presentation
        prs = Presentation(str(pptx_renderer.compile_pptx(self.spec(system=None), self.work / 'out' / 'c.pptx')))
        title = prs.slides[0]
        self.assertNotIn('pai:title_stroke', [sh.name for sh in title.shapes])
        self.assertTrue(any(sh.shape_type == 9 for sh in title.shapes))
        self.assertIn(' · ', next(sh for sh in title.shapes if sh.name == 'pai:title_meta').text_frame.text)

    def test_one_line_title_gets_one_line_in_aptos(self):
        from pptx.util import Emu
        spec = self.spec()
        spec['deck_meta']['delivery_mode'] = 'live'
        spec['slides'][0]['word_jobs']['takeaway_title']['text'] = 'Giao trễ dồn vào hai khung cao điểm và tốn 1,8 tỷ đồng mỗi quý.'
        spec['slides'][0]['word_jobs']['takeaway_title']['color_tie_spans'] = []
        title = next(sh for sh in content_slides(pptx_renderer.compile_pptx(spec, self.work / 'out' / 'l.pptx'))[0].shapes
                     if sh.name == 'pai:takeaway_title')
        self.assertLess(Emu(title.height).inches, 0.7)  # 28 pt, one line; the Arial estimate reserved two

    def test_html_title_slide_stroke(self):
        page = html_renderer.compile_html(self.spec(), self.work / 'o.html').read_text(encoding='utf-8')
        self.assertIn('<div class="title-stroke"></div>', page)
        self.assertNotIn('<div class="title-rule"></div>', page)

    def test_validator_accepts_the_field_and_rejects_unknown_systems(self):
        path = self.work / 'slide_spec.yaml'
        for system, expect_error in (('editorial', False), ('fancy', True)):
            path.write_text(yaml.safe_dump(self.spec(system), allow_unicode=True, sort_keys=False), encoding='utf-8')
            errors = validate_spec.validate_slide_spec_file(path)['errors']
            self.assertEqual(any('design_system' in e for e in errors), expect_error, errors[:3])


class EditorialDesignChecks(unittest.TestCase):
    """D-090 (Editorial step 5): design-system checks on the compiled deck and the content digest."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='pai_design_checks_')
        cls.work = Path(cls.tmp.name)
        cls.spec = yaml.safe_load((ROOT / '50_evals/runs/bench_en_coffee_two_tier/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        cls.spec['deck_meta']['design_system'] = 'editorial'
        with contextlib.redirect_stdout(io.StringIO()):
            cls.deck = pptx_renderer.compile_pptx(cls.spec, cls.work / 'editorial.pptx')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def findings(self, edit=None, spec=None):
        import design_qa
        from pptx import Presentation
        path = self.deck
        if edit:
            prs = Presentation(str(self.deck))
            edit(prs)
            path = self.work / f'edited_{id(edit)}.pptx'
            prs.save(str(path))
        return design_qa.design_findings(path, spec or self.spec)

    @staticmethod
    def shape(prs, name, slide=1):
        return next(sh for sh in prs.slides[slide].shapes if sh.name == name)

    def test_editorial_deck_passes_and_classic_is_not_checked(self):
        self.assertEqual(self.findings(), ([], []))
        classic = copy.deepcopy(self.spec)
        del classic['deck_meta']['design_system']
        self.assertEqual(self.findings(lambda prs: None, classic), ([], []))

    def test_text_colour_errors(self):
        from pptx.dml.color import RGBColor

        def off_token_grey(prs):
            self.shape(prs, 'pai:annotation').text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x77, 0x77, 0x77)

        def pale_grey(prs):  # the context grey is a mark colour, but too pale for words in a text box
            self.shape(prs, 'pai:annotation').text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x9E, 0x9E, 0x9E)

        def stray_hue(prs):
            self.shape(prs, 'pai:annotation').text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x7A, 0x1F, 0xA2)

        for edit, expect in ((off_token_grey, 'is not a design-system ink'), (pale_grey, 'below 4.5:1'), (stray_hue, 'neither an ink nor a data colour')):
            errors, _ = self.findings(edit)
            self.assertTrue(any(expect in e and 'D-090' in e for e in errors), (edit.__name__, errors))

    def test_warnings(self):
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches, Pt

        def caps_label(prs):
            self.shape(prs, 'pai:callout').text_frame.paragraphs[0].runs[0].text = 'IMPLICATION AND ACTION'

        def side_bar(prs):
            ann = self.shape(prs, 'pai:annotation')
            bar = prs.slides[1].shapes.add_shape(MSO_SHAPE.RECTANGLE, ann.left - Inches(0.15), ann.top, Inches(0.07), ann.height)
            bar.fill.solid()
            bar.fill.fore_color.rgb = RGBColor(0xD9, 0x5F, 0x02)

        def strong_fill(prs):
            self.shape(prs, 'pai:callout').fill.fore_color.rgb = RGBColor(0xFB, 0xB0, 0x70)

        def second_family(prs):
            self.shape(prs, 'pai:annotation').text_frame.paragraphs[0].runs[0].font.name = 'Georgia'

        def odd_size(prs):
            self.shape(prs, 'pai:annotation').text_frame.paragraphs[0].runs[0].font.size = Pt(11)

        cases = ((caps_label, 'set in capitals'), (side_bar, 'filled side bar'), (strong_fill, 'card fill'),
                 (second_family, 'second type family'), (odd_size, 'not a type-role size'))
        for edit, expect in cases:
            errors, warnings = self.findings(edit)
            self.assertEqual(errors, [], edit.__name__)
            self.assertTrue(any(expect in w for w in warnings), (edit.__name__, warnings))

    def test_title_stroke_and_hairlines_are_not_side_bars(self):
        _, warnings = self.findings()
        self.assertFalse(any('side bar' in w for w in warnings))

    def test_brand_face_is_the_one_family(self):
        spec = copy.deepcopy(self.spec)
        spec['deck_meta']['typography'] = {'font_family': 'Arial'}
        with contextlib.redirect_stdout(io.StringIO()):
            deck = pptx_renderer.compile_pptx(spec, self.work / 'brand.pptx')
        import design_qa
        self.assertFalse([w for w in design_qa.design_findings(deck, spec)[1] if 'type family' in w])

    def test_deck_digest(self):
        """D-146: a deck stays current when only the review results change; a pre-D-146 deck matches on the whole spec."""
        from spec_digest import deck_digest, deck_matches_spec, spec_sha256
        built, legacy = deck_digest(self.spec), spec_sha256(self.spec)
        self.assertTrue(deck_matches_spec(legacy, self.spec))
        reviewed = copy.deepcopy(self.spec)
        reviewed['g4_review_audit'] = {'human_g4': {'decision': 'accepted'}}
        reviewed['slides'][0]['claim_evidence_contract']['rendered_png_qa'] = {'zero_text_overlap_or_clipping': False}
        self.assertTrue(deck_matches_spec(built, reviewed))
        self.assertFalse(deck_matches_spec(legacy, reviewed))
        for edit in (lambda s: s['slides'][0]['word_jobs']['takeaway_title'].update(text='Changed.'),
                     lambda s: s['slides'][0].update(finish={'chart_height_in': 4.5}),
                     lambda s: s['deck_meta'].update(deck_title='Changed')):
            spec = copy.deepcopy(self.spec)
            edit(spec)
            self.assertFalse(deck_matches_spec(built, spec))
        for unknown in (None, ''):
            self.assertFalse(deck_matches_spec(unknown, self.spec))

    def test_content_digest(self):
        from spec_digest import content_digest
        base = content_digest(self.spec)
        spec = copy.deepcopy(self.spec)
        spec['slides'][0]['finish'] = {'chart_height_in': 4.5}
        spec['g4_review_audit'] = {'status': 'rerun'}
        spec['slides'][0]['claim_evidence_contract']['rendered_png_qa'] = {'zero_text_overlap_or_clipping': False}
        self.assertEqual(content_digest(spec), base)  # design adjustments and QA results are free
        for edit in (lambda s: s['slides'][0]['word_jobs']['takeaway_title'].update(text='Changed.'),
                     lambda s: s['slides'][0]['layout_spec'].update(layout_type='statement_or_transition'),
                     lambda s: s['deck_meta'].update(typography={'font_family': 'Arial'})):
            spec = copy.deepcopy(self.spec)
            edit(spec)
            self.assertNotEqual(content_digest(spec), base)


class FinishPass(unittest.TestCase):
    """D-091 (Editorial step 6): the finish block in the renderers and the validator, and the content-digest guard."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_finish_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)
        self.spec = yaml.safe_load((ROOT / '50_evals/runs/bench_en_coffee_two_tier/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        self.spec['deck_meta']['design_system'] = 'editorial'

    def process_slide(self, spec):
        return next(s for s in spec['appendix_slides'] if (s.get('diagram_spec') or {}).get('process_flow'))

    def errors(self, spec):
        return [e for e in validate_spec.validate_slide_spec_dict(spec, 't', ROOT / '50_evals/runs/bench_en_coffee_two_tier')['errors'] if 'D-091' in e]

    def test_break_index(self):
        self.assertEqual(pptx_renderer.title_break_index('Recover $2.4M in FY2026 through barista hiring', 5), 31)
        self.assertIsNone(pptx_renderer.title_break_index('Two words', 2))
        self.assertIsNone(pptx_renderer.title_break_index('Two words', 0))
        self.assertEqual(pptx_renderer.text_with_break('a b c', 1), 'a\nb c')

    def test_pptx_fields(self):
        from pptx import Presentation
        from pptx.util import Emu
        spec = copy.deepcopy(self.spec)
        spec['deck_meta']['title_slide']['finish'] = {'title_break_after': 5}
        spec['slides'][0]['finish'] = {'title_break_after': 1, 'side_card_cols': 3, 'chart_height_in': 4.0}
        self.process_slide(spec)['finish'] = {'diagram_height_in': 2.5}
        base = Presentation(str(pptx_renderer.compile_pptx(self.spec, self.work / 'base.pptx')))
        prs = Presentation(str(pptx_renderer.compile_pptx(spec, self.work / 'fin.pptx')))
        deck_title = next(sh for sh in prs.slides[0].shapes if sh.name == 'pai:deck_title')
        self.assertEqual(len(deck_title.text_frame.paragraphs[0]._p.findall(qn('a:br'))), 1)
        self.assertEqual(deck_title.text_frame.text.replace('\v', ' '), spec['deck_meta']['title_slide']['title'])
        title = next(sh for sh in prs.slides[1].shapes if sh.name == 'pai:takeaway_title')
        para = title.text_frame.paragraphs[0]
        self.assertEqual(len(para._p.findall(qn('a:br'))), 1)  # inside the Color Tie span "Seasonal drinks fell"
        tie = {str(r.font.color.rgb) for r in para.runs if r.text.strip() in ('Seasonal', 'drinks fell')}
        self.assertEqual(len(tie), 1)
        self.assertNotIn('18202B', tie)  # both halves keep the focal colour
        callout = next(sh for sh in prs.slides[1].shapes if sh.name == 'pai:callout')
        self.assertAlmostEqual(Emu(callout.width).inches, pptx_renderer.side_card_width_in(3), places=2)
        chart = next(sh for sh in prs.slides[1].shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        base_chart = next(sh for sh in base.slides[1].shapes if getattr(sh, 'has_chart', False) and sh.has_chart)
        self.assertLess(chart.height, base_chart.height)
        self.assertGreater(chart.width, base_chart.width)
        idx = 1 + len(spec['slides']) + spec['appendix_slides'].index(self.process_slide(spec))

        def lowest(p):
            group = next(sh for sh in p.slides[idx].shapes if sh.name == 'pai:diagram')
            return max(c.top + c.height for c in group.shapes)
        self.assertLess(lowest(prs), lowest(base))

    def test_preview_fields(self):
        from PIL import Image, ImageDraw
        draw = ImageDraw.Draw(Image.new('RGB', (1920, 200), 'white'))
        font = html_renderer.load_ttf_font(34, bold=True)
        args = dict(x=0, y=0, max_w=1800, text='Seasonal drinks fell sharply', spans=[], default_hex='#000000', font_reg=font, font_bold=font, line_height=44)
        self.assertEqual(html_renderer.draw_colored_paragraph_pil(draw, **args), 44)
        self.assertEqual(html_renderer.draw_colored_paragraph_pil(draw, **args, break_at=pptx_renderer.title_break_index(args['text'], 2)), 88)
        spec = copy.deepcopy(self.spec)
        base = html_renderer.export_slide_pngs(spec, self.work / 'pv0')[0]
        spec['slides'][0]['finish'] = {'title_break_after': 3, 'side_card_cols': 3, 'chart_height_in': 4.0}
        fin = html_renderer.export_slide_pngs(spec, self.work / 'pv1')[0]
        self.assertNotEqual(base.read_bytes(), fin.read_bytes())

    def test_html_fields(self):
        spec = copy.deepcopy(self.spec)
        spec['deck_meta']['title_slide']['finish'] = {'title_break_after': 5}
        spec['slides'][0]['finish'] = {'title_break_after': 3, 'side_card_cols': 4}
        page = html_renderer.compile_html(spec, self.work / 'o.html').read_text(encoding='utf-8')
        self.assertIn('Recover $2.4M in FY2026 through<br>barista', page)
        self.assertIn('style="grid-template-columns: 1fr 32.2%"', page)
        self.assertNotIn('align-self: start', page)
        spec['slides'][0]['finish']['chart_height_in'] = 3.5
        page = html_renderer.compile_html(spec, self.work / 'h.html').read_text(encoding='utf-8')
        self.assertIn('style="height: 68.0%; align-self: start"', page)
        self.assertIn('viewBox="0 0 760 279"', page)
        self.assertEqual(html_renderer.insert_br_html('<b>A &amp; B</b> C', 5), '<b>A &amp; B</b><br>C')

    def test_validator_rules(self):
        self.assertEqual(self.errors(self.spec), [])
        cases = (
            (lambda s: s['slides'][0].update(finish={'colour': 'red'}), 'are not finish fields'),
            (lambda s: s['slides'][0].update(finish={'chart_height_in': 4.03}), 'off the 0.05 in base unit'),
            (lambda s: s['slides'][0].update(finish={'diagram_height_in': 3.0}), 'only to `diagram` slides'),
            (lambda s: s['slides'][0].update(finish={'side_card_cols': 5}), '3 or 4 of the 12'),
            (lambda s: s['slides'][0].update(finish={'title_break_after': 40}), 'whole number of words'),
            (lambda s: s['deck_meta']['title_slide'].update(finish={'title_break_after': 1}), 'does not fit on one line'),
            (lambda s: s['deck_meta']['title_slide'].update(finish={'side_card_cols': 3}), 'only `title_break_after` applies'),
        )
        for edit, expect in cases:
            spec = copy.deepcopy(self.spec)
            edit(spec)
            self.assertTrue(any(expect in e for e in self.errors(spec)), (expect, self.errors(spec)))

    def test_content_digest_guard(self):
        from spec_digest import content_digest
        spec = copy.deepcopy(self.spec)
        spec['g4_review_audit']['finish'] = {'content_digest': content_digest(spec)}
        spec['slides'][0]['finish'] = {'side_card_cols': 4}
        self.assertEqual(self.errors(spec), [])
        spec['slides'][0]['word_jobs']['takeaway_title']['text'] = 'Seasonal drinks fell while core drinks grew.'
        self.assertTrue(any('content changed after the finish pass began' in e for e in self.errors(spec)))

    def test_deckctl_digest(self):
        from spec_digest import content_digest
        work = self.work / 'ws'
        (work / 'artifacts').mkdir(parents=True)
        shutil.copy(ROOT / '50_evals/runs/bench_en_coffee_two_tier/artifacts/slide_spec.yaml', work / 'artifacts/slide_spec.yaml')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(deckctl.cmd_digest(work), 0)
        spec = yaml.safe_load((work / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        self.assertEqual(out.getvalue().strip(), content_digest(spec))


def _frame(n, name='pai:annotation', box=(100.0, 100.0, 200.0, 50.0), ink=None, lines=('one line',)):
    left, top, width, height = box
    return {'slide_number': n, 'name': name, 'anchor': 1, 'left': left, 'top': top, 'width': width, 'height': height,
            'ink': list(ink or (left + 2, top + 2, width - 4, height - 10)), 'lines': list(lines)}


class TextBounds(unittest.TestCase):
    """D-113: TB1-TB5 from the text bounds PowerPoint measures; the overlap flag becomes the machine's."""

    def bounds(self, *frames):
        return {'slide_width_pt': 960.0, 'slide_height_pt': 540.0, 'frames': list(frames)}

    def errors(self, b, lang='en'):
        import text_bounds_qa
        return [m for _, m in text_bounds_qa.findings(b, lang)['errors']]

    def test_clean_frames_pass(self):
        import text_bounds_qa
        b = self.bounds(_frame(1), _frame(1, box=(400.0, 100.0, 200.0, 50.0)))
        self.assertEqual(self.errors(b), [])
        self.assertEqual(text_bounds_qa.clean_slides(b), {1: True})

    def test_tb1_text_past_its_frame(self):
        import text_bounds_qa
        b = self.bounds(_frame(2, ink=(100.0, 100.0, 200.0, 70.0)))
        self.assertTrue(any('[TB1' in m for m in self.errors(b)))
        self.assertEqual(text_bounds_qa.clean_slides(b), {2: False})

    def test_tb2_texts_overlap(self):
        b = self.bounds(_frame(1), _frame(1, name='pai:callout', box=(150.0, 110.0, 200.0, 50.0)))
        self.assertTrue(any('[TB2' in m for m in self.errors(b)))

    def test_tb2_neighbours_touching_pass(self):
        b = self.bounds(_frame(1, ink=(100.0, 100.0, 100.0, 40.0)), _frame(1, box=(201.0, 100.0, 100.0, 50.0), ink=(201.0, 100.0, 100.0, 40.0)))
        self.assertEqual(self.errors(b), [])

    def test_tb3_off_slide(self):
        b = self.bounds(_frame(1, box=(900.0, 100.0, 80.0, 50.0), ink=(902.0, 100.0, 70.0, 40.0)))
        self.assertTrue(any('[TB3' in m for m in self.errors(b)))

    def test_tb4_wider_than_frame_is_a_warning(self):
        import text_bounds_qa
        b = self.bounds(_frame(1, ink=(100.0, 100.0, 210.0, 40.0)))
        found = text_bounds_qa.findings(b)
        self.assertEqual(found['errors'], [])
        self.assertTrue(any('[TB4' in m for _, m in found['warnings']))

    def test_tb5_title_lines(self):
        import text_bounds_qa
        box = (40.0, 20.0, 880.0, 120.0)
        three = self.bounds(_frame(1, 'pai:takeaway_title', box, (40.0, 20.0, 870.0, 100.0), ('a ', 'b ', 'c')))
        self.assertTrue(any('[TB5' in m for m in self.errors(three)))
        two = self.bounds(_frame(1, 'pai:takeaway_title', box, (40.0, 20.0, 870.0, 70.0), ('a ', 'b')))
        self.assertEqual(self.errors(two), [])
        self.assertTrue(any('[TB5' in m for _, m in text_bounds_qa.findings(two, 'en')['warnings']))
        self.assertEqual(text_bounds_qa.findings(two, 'vi')['warnings'], [])

    def test_vi_line_breaks_skip_paragraph_ends(self):
        import text_bounds_qa
        b = self.bounds(_frame(1, lines=('Hợp tác xã ', 'càng lớn\r', 'Ý nghĩa')))
        self.assertEqual(text_bounds_qa.findings(b, 'vi')['line_breaks'], [(1, 'xã', 'càng')])
        self.assertEqual(text_bounds_qa.findings(b, 'en')['line_breaks'], [])

    def test_normalise_numbers_slides_like_the_spec(self):
        import json as _json
        import render_qa_pngs
        tmp = Path(tempfile.mkdtemp(prefix='pai_tb_'))
        self.addCleanup(shutil.rmtree, tmp, True)
        pptx = tmp / 'deck.pptx'
        pptx.write_bytes(b'not a real deck')
        raw = tmp / 'raw.json'
        raw.write_text(_json.dumps({'slide_width_pt': 960, 'slide_height_pt': 540, 'frames': {
            'slide_index': 3, 'name': 'pai:callout', 'anchor': 1, 'left': 1.04, 'top': 2.0, 'width': 3.0, 'height': 4.0,
            'ink': [1.04, 2.0, 3.0, 4.0], 'lines': 'one line'}}), encoding='utf-8-sig')
        out = render_qa_pngs.normalise_text_bounds(raw, pptx, title_first=True)
        self.assertEqual(out['pptx_sha256'], file_sha256(pptx))
        self.assertEqual(out['frames'][0]['slide_number'], 2)
        self.assertEqual(out['frames'][0]['left'], 1.0)
        self.assertEqual(out['frames'][0]['lines'], ['one line'])

    def workspace(self):
        tmp = Path(tempfile.mkdtemp(prefix='pai_tb_ws_'))
        self.addCleanup(shutil.rmtree, tmp, True)
        work = tmp / 'run'
        shutil.copytree(ROOT / '50_evals/runs/bench_en_software_1plus4', work)
        return work

    def measure(self, work, frames, source='pptx_powerpoint', pptx_hash=None):
        import json as _json
        pptx = work / 'output/presentation.pptx'
        b = self.bounds(*frames)
        b['pptx_sha256'] = pptx_hash or file_sha256(pptx)
        path = work / 'renders/text_bounds.json'
        path.write_text(_json.dumps(b), encoding='utf-8')
        mpath = work / 'renders/render_manifest.json'
        manifest = _json.loads(mpath.read_text(encoding='utf-8'))
        manifest['render_source'] = source
        manifest['text_bounds'] = {'file': 'text_bounds.json', 'sha256': file_sha256(path), 'frames': len(frames)}
        mpath.write_text(_json.dumps(manifest), encoding='utf-8')

    def validate(self, work):
        return validate_spec.validate_slide_spec_file(work / 'artifacts/slide_spec.yaml', work)

    def test_validator_rejects_measured_clipping(self):
        work = self.workspace()
        self.measure(work, [_frame(1, 'pai:takeaway_title', (40.0, 20.0, 880.0, 34.0), (40.0, 20.0, 870.0, 68.0))])
        res = self.validate(work)
        self.assertTrue(any('[G4.10 / D-113]' in e and 'says true' in e for e in res['errors']))

    def test_clean_measurement_makes_the_flag_machine_checked(self):
        work = self.workspace()
        flag = 'slides[].claim_evidence_contract.rendered_png_qa.zero_text_overlap_or_clipping'
        self.assertIn(flag, self.validate(work)['self_attested'])
        self.measure(work, [_frame(1)])
        res = self.validate(work)
        self.assertTrue(res['valid'], res['errors'])
        self.assertNotIn(flag, res['self_attested'])
        self.assertIn('text_bounds', res['machine_checks'])

    def test_untrusted_bounds_are_ignored(self):
        import text_bounds_qa
        work = self.workspace()
        bad = [_frame(1, ink=(100.0, 100.0, 200.0, 90.0))]
        self.measure(work, bad, source='pptx_libreoffice')
        self.assertIsNone(text_bounds_qa.load_bounds(work / 'renders', work / 'output/presentation.pptx'))
        self.measure(work, bad, pptx_hash='0' * 64)
        self.assertIsNone(text_bounds_qa.load_bounds(work / 'renders', work / 'output/presentation.pptx'))
        self.assertFalse(any('D-113' in e for e in self.validate(work)['errors']))

    @unittest.skipUnless(sys.platform == 'win32', 'PowerPoint bounds are read through Windows COM')
    def test_powerpoint_measures_a_clipped_title(self):
        import render_qa_pngs
        import text_bounds_qa
        from pptx import Presentation
        from pptx.util import Inches
        if not render_qa_pngs.find_powerpoint():
            self.skipTest('Microsoft PowerPoint is not installed')
        work = self.workspace()
        deck = work / 'output/presentation.pptx'
        prs = Presentation(str(deck))
        title = next(sh for sh in content_slides(prs)[0].shapes if sh.name == 'pai:takeaway_title')
        title.width = Inches(4)
        prs.save(str(deck))
        render_qa_pngs.render_qa_pngs(deck, work / 'renders', renderer='powerpoint')
        b = text_bounds_qa.load_bounds(work / 'renders', deck)
        self.assertIsNotNone(b)
        errors = [m for _, m in text_bounds_qa.findings(b)['errors']]
        self.assertTrue(any('[TB1' in m and 'pai:takeaway_title' in m for m in errors), errors)


class NegativeBarLabels(CoffeeWorkspace, unittest.TestCase):
    """D-137 (run 6): PowerPoint mirrors a label's offset on a negative clustered bar, LibreOffice does not."""

    def deck(self, family='horizontal_bar_chart'):
        from pptx_renderer import compile_pptx
        spec = self.spec()
        slide = spec['slides'][1]
        panel = slide['visual_spec']['panels'][0]
        panel['chart_family'] = family
        panel['series'][0]['direct_label_placement'] = 'bar_end'
        dps = panel['series'][0]['data_points']
        for dp in dps:
            dp.update(ci_low=dp['value'] - 3, ci_high=dp['value'] + 3)
        self.assertTrue(any(dp['value'] < 0 for dp in dps) and any(dp['value'] > 0 for dp in dps))
        return compile_pptx(spec, self.work / f'{family}.pptx')

    def offsets(self, path, axis):
        """(value, offset) of the whisker labels of the first chart with both signs."""
        import render_qa_pngs
        from pptx import Presentation
        for charts in render_qa_pngs.charts_by_slide(Presentation(str(path))).values():
            for chart in charts:
                values, labels = render_qa_pngs._series_parts(chart.plots[0].series[0]._element)
                found = [(values[i], float(x.get('val'))) for i, d in sorted(labels.items())
                         for x in d.xpath(f'./c:layout/c:manualLayout/c:{axis}') if float(x.get('val'))]
                if any(v < 0 for v, _ in found) and any(v > 0 for v, _ in found):
                    return found
        self.fail('no chart with offset labels on both signs')

    def test_offset_is_written_for_powerpoint_and_turned_for_libreoffice(self):
        import render_qa_pngs
        for family, axis, outward in (('horizontal_bar_chart', 'x', 1), ('vertical_bar_chart', 'y', -1)):
            path = self.deck(family)
            before = file_sha256(path)
            self.assertTrue(all(o * outward > 0 for _, o in self.offsets(path, axis)))  # PowerPoint mirrors the negative ones
            out = self.work / f'lo_{axis}'
            out.mkdir()
            copy_ = render_qa_pngs.libreoffice_copy(path, out)
            self.assertNotEqual(copy_, path)
            self.assertEqual(copy_.name, path.name)  # the PDF keeps the deck's name
            self.assertEqual(file_sha256(path), before)
            self.assertTrue(all(o * outward * v > 0 for v, o in self.offsets(copy_, axis)))

    def test_deck_without_negative_offsets_is_not_copied(self):
        import render_qa_pngs
        path = ROOT / '50_evals/runs/bench_en_software_1plus4/output/presentation.pptx'
        self.assertEqual(render_qa_pngs.libreoffice_copy(path, self.work), path)

    def label(self, **over):
        # run 6 slide 2, "Income Q5 vs Q3", as PowerPoint measured it after the fix
        item = {'slide_number': 2, 'text': '-13.9', 'value': -13.9, 'horizontal': True, 'whisker': 5.3,
                'label': [191.5, 228.7, 52.8, 22.6], 'bar': [275.6, 236.9, 64.0, 14.2]}
        item.update(over)
        return item

    def test_tb6_label_on_its_bar(self):
        import text_bounds_qa
        up = dict(value=10.0, horizontal=False, whisker=2.0, bar=[100.0, 200.0, 30.0, 100.0])
        down = dict(up, value=-10.0)
        cases = ((self.label(), False), (self.label(label=[240.0, 228.7, 52.8, 22.6]), True), (self.label(whisker=0.0, label=[225.0, 228.7, 52.8, 22.6]), False),
                 (self.label(**up, label=[95.0, 155.0, 40.0, 22.0]), False), (self.label(**up, label=[95.0, 178.0, 40.0, 22.0]), True),
                 (self.label(**down, label=[95.0, 322.0, 40.0, 22.0]), False), (self.label(**down, label=[95.0, 290.0, 40.0, 22.0]), True))
        for item, bad in cases:
            b = {'slide_width_pt': 960.0, 'slide_height_pt': 540.0, 'frames': [], 'chart_labels': [item]}
            self.assertEqual(any('[TB6' in m for _, m in text_bounds_qa.findings(b)['errors']), bad, item)
            self.assertEqual(text_bounds_qa.clean_slides(b), {2: not bad})
        unread = text_bounds_qa.findings({'frames': [], 'charts_not_measured': 2})
        self.assertTrue(any('could not read' in m for _, m in unread['warnings']))

    @unittest.skipUnless(sys.platform == 'win32', 'PowerPoint labels are read through Windows COM')
    def test_powerpoint_puts_negative_labels_past_the_whisker(self):
        import render_qa_pngs
        import text_bounds_qa
        if not render_qa_pngs.find_powerpoint():
            self.skipTest('Microsoft PowerPoint is not installed')
        for family in ('horizontal_bar_chart', 'vertical_bar_chart'):
            path = self.deck(family)
            for turned in (False, True):  # the copy for LibreOffice is the defect run 6 delivered
                out = self.work / f'{family}_{turned}'
                out.mkdir()
                deck = render_qa_pngs.libreoffice_copy(path, out) if turned else path
                render_qa_pngs.render_qa_pngs(deck, out / 'renders', renderer='powerpoint')
                b = text_bounds_qa.load_bounds(out / 'renders', deck)
                self.assertTrue(any(x['value'] < 0 for x in b['chart_labels']))
                self.assertEqual(b['charts_not_measured'], 0)
                self.assertEqual(any('[TB6' in m for _, m in text_bounds_qa.findings(b)['errors']), turned, (family, turned, b['chart_labels']))


class CategoryLabelFit(CompileWorkspace, unittest.TestCase):
    """D-139 (run 6): the first build stopped on category labels that `validate` had passed."""
    RUN = ROOT / '50_evals/runs/bench_en_coffee_two_tier'
    LONG = ['Coalition voters: Renter vs Mortgagor', 'Coalition voters: Renter vs Own-Outright', 'Greens voters: Renter vs Own-Outright',
            'Labour voters: Renter vs Mortgagor', 'Labour voters: Renter vs Own-Outright', 'Labour voters: Mortgagor vs Own-Outright']

    def deck(self, labels, family='dot_whisker_chart', panels=1):
        """The first chart slide of the benchmark, redrawn with these categories."""
        spec = self.spec()
        slide = next(s for s in spec['slides'] if (s.get('visual_spec') or {}).get('panels'))
        panel = slide['visual_spec']['panels'][0]
        panel['chart_family'] = family
        panel['x_axis']['categories'] = list(labels)
        series = panel['series'][0]
        series['data_points'] = [{**series['data_points'][0], 'category': c, 'value': 10.0 + i} for i, c in enumerate(labels)]
        panel['series'] = [series]
        slide['visual_spec']['panels'] = [{**copy.deepcopy(panel), 'panel_id': f'p{i}'} for i in range(panels)]
        slide['layout_spec']['layout_type'] = 'one_sided_right_text' if panels == 1 else 'two_sided_paired_views'
        slide['progressive_reveal'] = {'enabled': False}
        spec['slides'], spec['appendix_slides'] = [slide], []
        return spec

    def found(self, spec):
        res = validate_spec.validate_slide_spec_dict(spec, 't', self.work)
        self.assertIn('category_label_fit', res['machine_checks'])
        return [[m for m in res[k] if 'D-139' in m] for k in ('errors', 'warnings')]

    def test_labels_that_stop_the_build_are_an_error_per_panel(self):
        spec = self.deck([f'{c} in the survey of 2023' for c in self.LONG], panels=2)
        errors, warnings = self.found(spec)
        self.assertEqual((len(errors), warnings), (2, []), (errors, warnings))
        self.assertIn("panel 'p0'", errors[0])
        self.assertIn('horizontal_bar_chart', errors[0])
        with self.assertRaisesRegex(ValueError, "slide '.+' panel 'p0': Category labels do not fit"):
            pptx_renderer.compile_pptx(spec, self.work / 'output/x.pptx')

    def test_hidden_labels_are_a_warning_and_the_build_still_warns(self):
        spec = self.deck(['Renter vs Mortgagor', 'Renter vs Owner', 'Mortgagor vs Owner', 'Single parent', 'Couple with kids', 'Aged 65 and over',
                          'Employed', 'Income Q1 vs Q3', 'Income Q5 vs Q3'], panels=2)
        errors, warnings = self.found(spec)
        self.assertEqual((errors, len(warnings)), ([], 2), (errors, warnings))
        self.assertIn('are hidden', warnings[0])
        self.assertIsNone(pptx_renderer.LABEL_FIT_LOG)
        before = len(pptx_renderer.RENDER_WARNINGS)
        with contextlib.redirect_stderr(io.StringIO()):
            pptx_renderer.compile_pptx(spec, self.work / 'output/x.pptx')
        self.assertTrue(any('are hidden' in w for w in pptx_renderer.RENDER_WARNINGS[before:]))

    def test_labels_that_fit_and_horizontal_bars_are_quiet(self):
        before = len(pptx_renderer.RENDER_WARNINGS)
        self.assertEqual(self.found(self.deck(['Q1', 'Q2', 'Q3', 'Q4'])), [[], []])
        self.assertEqual(self.found(self.deck(self.LONG, 'horizontal_bar_chart')), [[], []])
        self.assertEqual(self.found(self.spec()), [[], []])
        self.assertEqual(len(pptx_renderer.RENDER_WARNINGS), before)

    def test_a_chart_that_cannot_be_drawn_is_said_not_hidden(self):
        with patch.object(pptx_renderer, 'render_single_slide_state', side_effect=KeyError('boom')):
            errors, warnings = self.found(self.spec())
        self.assertEqual((errors, len(warnings)), ([], 1))
        self.assertIn('were not checked', warnings[0])
        self.assertIsNone(pptx_renderer.LABEL_FIT_LOG)


class LedgerSignificance(unittest.TestCase):
    """D-141 (run 6, F-03): tables with p-value or interval columns instead of stars."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='pai_ledger_')
        self.addCleanup(tmp.cleanup)
        self.inputs = Path(tmp.name)

    def ledger(self, table, significance, direction='positive', ref='t.csv!R2C2'):
        (self.inputs / 't.csv').write_text(table, encoding='utf-8')
        entry = {'question': 'q', 'variable': 'v', 'direction': direction, 'significance': significance, 'source_cell_ref': ref, 'reported_on': [1]}
        return validate_spec.evidence_ledger_issues([entry], self.inputs)

    def test_p_value_column(self):
        head = 'contrast,estimate_pp,ci95_low_pp,ci95_high_pp,p_value\n'
        for row, sig, errors, warnings in (
            ('Q1 vs Q3,22.2,14.2,30.1,0.0', 'significant', 0, 0), ('Q1 vs Q3,22.2,14.2,30.1,0.0', 'not_significant', 1, 0),
            ('Renter,2.6,-1.8,6.9,0.2444', 'not_significant', 0, 0), ('Renter,2.6,-1.8,6.9,0.2444', 'significant', 1, 0),
            ('Greens,12.5,-0.9,25.9,0.067', 'significant', 0, 1), ('Greens,12.5,-0.9,25.9,0.067', 'not_significant', 0, 0),
            ('Q1,22.2,14.2,30.1,<0.001', 'significant', 0, 0), ('Q1,22.2,14.2,30.1,<0.05', 'not_significant', 1, 0)):
            e, w = self.ledger(head + row, sig)
            self.assertEqual((len(e), len(w)), (errors, warnings), (row, sig, e, w))
        e, _ = self.ledger(head + 'Q5 vs Q3,-13.9,-19.2,-8.6,0.0', 'significant')
        self.assertIn("direction 'positive' disagrees", e[0])

    def test_interval_can_refute_but_not_prove(self):
        head = 'tenure,estimate_pct,ci95_low_pct,ci95_high_pct\n'
        e, w = self.ledger(head + 'Renter,50.0,43.0,57.1', 'significant')
        self.assertEqual((e, len(w)), ([], 1))
        self.assertIn('not_tested', w[0])
        self.assertEqual(self.ledger(head + 'Renter,50.0,43.0,57.1', 'not_tested'), ([], []))
        self.assertEqual(len(self.ledger(head + 'Gap,2.6,-1.8,6.9', 'significant')[0]), 1)
        self.assertEqual(self.ledger(head + 'Gap,2.6,-1.8,6.9', 'not_significant'), ([], []))
        self.assertEqual(self.ledger('x,est,ci99_low,ci99_high\nGap,2.6,-0.1,5.3', 'significant')[0], [])

    def test_columns_that_are_not_a_test(self):
        for table in ('group,share,p\nRenter,50,0.4', 'year,Lower secondary,Upper secondary\n2020,-5,5', 'x,a,a_p_value,b\nq,1,0.5,2'):
            e, w = self.ledger(table, 'significant')
            self.assertEqual((e, len(w)), ([], 1), table)
            self.assertIn('not machine-checked', w[0])
        self.assertEqual(validate_spec.p_value_column(['term', 'estimate', 'p']), 2)
        e, w = self.ledger('term,estimate,p_value\nRenter,2.6,0.2', 'significant', ref='t.csv!R2C3')  # the p-value itself is cited
        self.assertEqual((e, len(w)), ([], 1))

    def test_interval_headers(self):
        for header in (['ci_low', 'ci_high'], ['ci95_lo_pp', 'ci95_hi_pp'], ['lb95', 'ub95'], ['lb95_pp', 'ub95_pp'], ['95% CI lower', '95% CI upper'],
                       ['Lower', 'Upper'], ['lower_bound', 'upper_bound'], ['Lower 95% CI', 'Upper 95% CI']):
            self.assertEqual(validate_spec.interval_columns(header), (0, 1), header)
        for header in (['Lower secondary', 'Upper secondary'], ['a_ci_low', 'a_ci_high', 'b_ci_low', 'b_ci_high'], ['low', 'high']):
            self.assertIsNone(validate_spec.interval_columns(header), header)
        (self.inputs / 'm.csv').write_text('g,est,Lower CI or age 30-49,Upper CI or age 50-64\nRenter,5,1,9\n', encoding='utf-8')  # run 5's merged table
        self.assertIn('Lower CI or age', validate_spec.source_interval_hint(validate_spec.SourceResolver(self.inputs), 'm.csv!R2C2'))

    def test_focal_estimate_without_stars(self):
        (self.inputs / 't.csv').write_text('term,estimate,p_value\nRenter,2.6,0.2444\nIncome,22.2,0.0\n', encoding='utf-8')
        resolver = validate_spec.SourceResolver(self.inputs)
        for row, kind, errors in ((2, 'model_estimate', 1), (3, 'model_estimate', 0), (2, 'observed', 0)):
            point = {'category': 'x', 'value': 1, 'source_cell_ref': f't.csv!R{row}C2'}
            panel = {'panel_id': 'p', 'chart_family': 'horizontal_bar_chart', 'metric_kind': kind, 'uncertainty_omitted_reason': 'r',
                     'series': [{'series_name': 's', 'visual_role': 'focal_primary_tier1', 'data_points': [point]}]}
            found, _ = validate_spec.research_panel_issues('s1', {'visual_spec': {'panels': [panel]}}, resolver, False)
            self.assertEqual(len([x for x in found if 'D-119' in x]), errors, (row, kind, found))


class EstimatesLeftOut(unittest.TestCase):
    """D-142 (run 6, slide 6): the note said '3 minor nulls' were left out; seven were, five of them significant."""
    TABLE = 'within,contrast,estimate_pp,ci95_low_pp,ci95_high_pp,p_value\n' + '\n'.join((
        'Mortgagor,Greens vs Coalition,19.9,11.3,28.4,0.0', 'Mortgagor,Greens vs Labour,12.0,4.4,19.5,0.0019',
        'Owner,Greens vs Coalition,14.0,4.5,23.5,0.0038', 'Owner,Greens vs Labour,-4.7,-13.5,4.1,0.2979', 'Owner,Labour vs Coalition,18.7,12.0,25.4,0.0'))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='pai_left_')
        self.addCleanup(tmp.cleanup)
        self.inputs = Path(tmp.name)

    def slide(self, rows, name='s1', **contract):
        points = [{'category': str(r), 'value': 1, 'source_cell_ref': f't.csv!R{r}C3'} for r in rows]
        return {'slide_id': name, 'claim_evidence_contract': contract,
                'visual_spec': {'panels': [{'panel_id': 'p', 'metric_kind': 'model_estimate', 'series': [{'data_points': points}]}]}}

    def warns(self, *slides, table=None):
        (self.inputs / 't.csv').write_text(table or self.TABLE, encoding='utf-8')
        return validate_spec.estimates_left_out_warnings(list(slides), validate_spec.SourceResolver(self.inputs))

    def test_significant_estimates_left_out_are_named_and_counted(self):
        w = self.warns(self.slide([2, 4, 5]))
        self.assertEqual(len(w), 1, w)
        self.assertIn('2 estimates reach no slide and 2 of them are significant', w[0])
        self.assertIn('Owner · Labour vs Coalition +18.7', w[0])
        wrong = self.warns(self.slide([2, 4, 5], estimates_left_out={'count': 1, 'significant': 0, 'reason': 'minor nulls'}))
        self.assertIn('records 1 left out, 0 of them significant, but the source table has 2 and 2', wrong[0])
        self.assertEqual(self.warns(self.slide([2, 4, 5], estimates_left_out={'count': 2, 'significant': 2, 'reason': 'space'})), [])

    def test_quiet_cases(self):
        self.assertEqual(self.warns(self.slide([2, 3, 4, 5, 6])), [])
        self.assertEqual(self.warns(self.slide([2, 3, 4, 6])), [])  # only a null is left out
        self.assertEqual(self.warns(self.slide([2, 4])), [])  # a selection, not most of the table
        table = {'slide_id': 's2', 'table_spec': {'rows': [{'cells': [{'source_cell_ref': 't.csv!R3C3'}, {'source_cell_ref': 't.csv!R6C3'}]}]}}
        self.assertEqual(self.warns(self.slide([2, 4, 5]), table), [])  # an appendix table shows the rest
        levels = 'within,x,estimate_pct,ci95_low_pct,ci95_high_pct\n' + '\n'.join(f'a,{i},50,40,60' for i in range(5))
        self.assertEqual(self.warns(self.slide([2, 4, 5]), table=levels), [])

    def test_contract_accepts_the_field(self):
        spec = yaml.safe_load((ROOT / '50_evals/runs/bench_en_coffee_two_tier/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        spec['slides'][1]['claim_evidence_contract']['estimates_left_out'] = {'count': 0, 'significant': 0, 'reason': 'none'}
        res = validate_spec.validate_slide_spec_dict(spec, 't', ROOT / '50_evals/runs/bench_en_coffee_two_tier')
        self.assertEqual([m for m in res['errors'] + res['warnings'] if 'estimates_left_out' in m], [])


class AnnotationOrder(CoffeeWorkspace, unittest.TestCase):
    """D-142 (run 6, slide 3): the renter card stood under the Mortgagor panel because the spec listed it first."""

    def slide(self, layout, panels, targets, marker=None):
        anns = [{'text': f'note {t}', 'target_panel_id': t, **({'marker': marker} if marker else {})} for t in targets]
        return {'layout_spec': {'layout_type': layout}, 'visual_spec': {'panels': panels}, 'word_jobs': {'annotations': anns}}

    def order(self, slide):
        chart_marks.order_annotations(slide)
        return [a['target_panel_id'] for a in slide['word_jobs']['annotations']]

    def test_order_follows_the_panels(self):
        two = [{'panel_id': 'a'}, {'panel_id': 'b'}]
        self.assertEqual(self.order(self.slide('two_sided_paired_views', two, ['b', 'a'])), ['a', 'b'])
        grid = [{'panel_id': 'a', 'grid_position': {'row': 1, 'col': 2}}, {'panel_id': 'b', 'grid_position': {'row': 1, 'col': 1}}]
        self.assertEqual(self.order(self.slide('small_multiples_grid', grid, ['a', 'b'])), ['b', 'a'])
        self.assertEqual(self.order(self.slide('two_sided_paired_views', two, ['b', 'other'])), ['b', 'other'])
        self.assertEqual(self.order(self.slide('two_sided_paired_views', two, ['b', 'a'], marker=1)), ['b', 'a'])
        self.assertEqual(self.order(self.slide('one_sided_right_text', two, ['b', 'a'])), ['b', 'a'])

    def test_cards_stand_under_their_panels(self):
        spec = self.spec()
        slide = next(s for s in spec['slides'] if len((s.get('visual_spec') or {}).get('panels') or []) == 2)
        panels = [p['panel_id'] for p in slide['visual_spec']['panels']]
        long = ' with enough further words in the sentence to keep it on a card and off the chart itself.'
        slide['word_jobs']['annotations'] = [{'text': n + long, 'target_panel_id': p, 'anchor_data_point': '-', 'color_tie_spans': []}
                                             for n, p in (('Right note', panels[1]), ('Left note', panels[0]))]
        slide['progressive_reveal'] = {'enabled': False}
        spec['slides'], spec['appendix_slides'] = [slide], []
        before = copy.deepcopy(spec)
        out = pptx_renderer.compile_pptx(spec, self.work / 'output/x.pptx')
        self.assertEqual(spec, before)
        left = {w: sh.left for sh in content_slides(out)[0].shapes if sh.has_text_frame for w in ('Left', 'Right') if sh.text_frame.text.startswith(f'{w} note')}
        self.assertLess(left['Left'], left['Right'])
        html = html_renderer.compile_html(spec, self.work / 'output/x.html').read_text(encoding='utf-8')
        body = html[html.index('<body'):]
        self.assertLess(body.index('Left note'), body.index('Right note'))


class ApprovedPlanRows(CompileWorkspace):
    """Edits to one row of the G3 table."""
    RUN = ROOT / '50_evals/runs/bench_vi_xe_dien_compile'

    def plan_row(self, n, old, new):
        path = self.work / 'artifacts/storyline.md'
        lines = path.read_text(encoding='utf-8').split('\n')
        start = next(i for i, x in enumerate(lines) if validate_spec.G3_SECTION_RE.match(x))
        i = next(i for i in range(start, len(lines)) if lines[i].startswith(f'| **{n}** |'))
        self.assertIn(old, lines[i])
        lines[i] = lines[i].replace(old, new)
        path.write_text('\n'.join(lines), encoding='utf-8')


class ApprovedPlan(ApprovedPlanRows, unittest.TestCase):
    """D-138 (run 6): slides changed chart, title and amount of data after the owner approved G3."""

    def drift(self, spec=None):
        res = validate_spec.validate_slide_spec_dict(spec or self.spec(), 't', self.work)
        self.assertEqual([e for e in res['errors'] if 'D-138' in e], [])
        return [w for w in res['warnings'] if 'D-138' in w]

    def test_approved_plan_kept_is_quiet(self):
        self.assertEqual(self.drift(), [])
        self.assertIn('approved_plan', validate_spec.validate_slide_spec_dict(self.spec(), 't', self.work)['machine_checks'])

    def test_title_family_layout_and_values(self):
        spec = self.spec()
        self.slide(spec, 1)['word_jobs']['takeaway_title']['text'] = 'Nhiên liệu chiếm 2,1 tỷ đồng mỗi năm.'
        w = self.drift(spec)
        self.assertEqual(len(w), 1, w)
        self.assertIn("the title was 'Nhiên liệu là khoản lớn nhất", w[0])
        self.plan_row(2, '**Biểu đồ thanh ngang', '`dot_plot`, `values: 99` **Biểu đồ thanh ngang')
        w = self.drift()
        self.assertEqual(len(w), 1, w)
        self.assertIn('the chart was dot_plot, not horizontal_bar_chart', w[0])
        self.assertIn('had 99 values', w[0])
        spec = self.spec()
        self.slide(spec, 2)['claim_evidence_contract']['plan_change'] = 'Đổi sang thanh ngang; chủ dự án: "đồng ý".'
        self.assertEqual(self.drift(spec), [])
        spec = self.spec()
        self.slide(spec, 5)['layout_spec']['layout_type'] = 'executive_summary'
        self.assertTrue(any('the layout was statement_or_transition' in x for x in self.drift(spec)))

    def test_unselected_options_and_prose_do_not_count(self):
        self.plan_row(2, '(`Rejected`)', '(`Rejected`, `dot_plot`)')
        self.plan_row(2, '*Shows:*', 'not a dot_plot; *Shows:*')
        self.assertEqual(self.drift(), [])

    def test_nothing_before_approval_or_without_a_table(self):
        spec = self.spec()
        self.slide(spec, 1)['word_jobs']['takeaway_title']['text'] = 'Nhiên liệu chiếm 2,1 tỷ đồng mỗi năm.'
        self.story(lambda f: f.update(checkpoint_g3_status='draft'))
        self.assertEqual(self.drift(spec), [])
        self.assertEqual(validate_spec.approved_plan('# No section 5\n'), {})


class NothingAddedByTheBuild(CoffeeWorkspace, unittest.TestCase):
    """D-143 (run 7): the HTML invented a heading, an axis grew without a word, and two cards left a column empty."""

    def statement(self, steps, callout=None, **jobs):
        spec = self.spec()
        slide = spec['slides'][0]
        for k in ('visual_spec', 'table_spec', 'diagram_spec'):
            slide.pop(k, None)
        slide['layout_spec'] = {'layout_type': 'statement_or_transition', 'emphasis': 'standard'}
        slide['progressive_reveal'] = {'enabled': False}
        slide['word_jobs'] = {'takeaway_title': slide['word_jobs']['takeaway_title'], 'source_footnote': 'Source: survey.', **jobs,
                              'implementation_steps': [{'title': f'Step {i}', 'description': f'Body of step {i}.'} for i in range(steps)]}
        if callout:
            slide['word_jobs']['recommendation_callout'] = {'text': callout}
        spec['slides'], spec['appendix_slides'] = [slide], []
        return spec

    def body(self, spec):
        html = html_renderer.compile_html(spec, self.work / 'output/x.html').read_text(encoding='utf-8')
        return html[html.index('<body'):]

    def test_no_heading_without_a_callout(self):
        for steps in (2, 3):
            body = self.body(self.statement(steps))
            self.assertNotIn('PRIMARY ACTION', body)
            self.assertNotIn('class="hero-action-box"', body)
            self.assertIn(f'repeat({steps}, 1fr)', body)
            self.assertIn(f'Body of step {steps - 1}.', body)
        self.assertIn('PRIMARY ACTION REQUESTED TODAY', self.body(self.statement(3, 'Approve the pilot.')))

    def test_two_cards_fill_the_width(self):
        columns = pptx_renderer.statement_columns
        jobs = lambda *a, **k: self.statement(*a, **k)['slides'][0]['word_jobs']  # noqa: E731
        self.assertEqual([columns(jobs(n, 'Text.')) for n in (0, 1, 2, 3, 4)], [(3, 2), (3, 2), (2, 2), (3, 2), (4, 3)])
        self.assertEqual(columns(jobs(2, 'Text.', side_image={'path': 'x.png'})), (3, 2))
        self.assertEqual([columns(jobs(n)) for n in (1, 2, 3)], [(1, 1), (2, 2), (3, 3)])
        out = pptx_renderer.compile_pptx(self.statement(2, 'Approve the pilot.'), self.work / 'output/x.pptx')
        box = {w: sh for sh in content_slides(out)[0].shapes if sh.has_text_frame for w in ('Approve', 'Step 0', 'Step 1') if w in sh.text_frame.text}
        self.assertAlmostEqual(box['Approve'].width, box['Step 1'].left + box['Step 1'].width - box['Step 0'].left, delta=20)
        self.assertIn('grid-column: 1 / span 2', self.body(self.statement(2, 'Approve the pilot.')))

    def bars(self, suffix, **axis):
        spec = self.spec()
        slide = next(s for s in spec['slides'] if (s.get('visual_spec') or {}).get('panels'))
        panel = {**slide['visual_spec']['panels'][0], 'panel_id': 'p0', 'chart_family': 'horizontal_bar_chart'}
        point = panel['series'][0]['data_points'][0]
        panel['x_axis'] = {**panel['x_axis'], 'categories': ['Greens', 'Labour', 'Coalition']}
        panel['y_axis'] = {**panel['y_axis'], **axis}
        panel['series'] = [{**panel['series'][0], 'direct_label_placement': 'bar_end', 'data_points': [
            {**point, 'category': c, 'value': v, 'formatted_label': f'{v:+g}{suffix}', 'ci_low': v - 8, 'ci_high': v + 8}
            for c, v in (('Greens', 19.9), ('Labour', -4.7), ('Coalition', -13.9))]}]
        slide['visual_spec']['panels'] = [panel, {**copy.deepcopy(panel), 'panel_id': 'p1'}]
        slide['layout_spec']['layout_type'] = 'two_sided_paired_views'
        slide['progressive_reveal'] = {'enabled': False}
        spec['slides'], spec['appendix_slides'] = [slide], []
        return spec

    def test_a_stretched_axis_is_reported_before_and_by_the_build(self):
        def stretched(spec):
            return [m for m in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'D-143' in m]
        long = self.bars(' (not statistically significant)', min=-30, max=45)
        w = stretched(long)
        self.assertEqual({p for p in ('p0', 'p1') for m in w if p in m}, {'p0', 'p1'}, w)
        self.assertIn('stretch', ' '.join(w))
        self.assertEqual(stretched(self.bars('', min=-60, max=40)), [])
        pptx_renderer.AXIS_NOTES.clear()
        with contextlib.redirect_stderr(io.StringIO()) as err:
            out = pptx_renderer.compile_pptx(long, self.work / 'output/x.pptx')
        self.assertIn('stretch the value axis', err.getvalue())
        chart = next(sh.chart for sh in content_slides(out)[0].shapes if sh.has_chart)
        drawn = f'{chart.value_axis.minimum_scale:g} to {chart.value_axis.maximum_scale:g} (spec: -30 to 45)'
        notes = {k[2]: v for k, v in pptx_renderer.AXIS_NOTES.items() if k[0] == 'pptx'}
        self.assertEqual(notes, {'p0': drawn, 'p1': drawn})
        pptx_renderer.AXIS_NOTES.clear()
        pptx_renderer.compile_pptx(self.bars('', min=-60, max=40), self.work / 'output/x.pptx')
        self.assertEqual(pptx_renderer.AXIS_NOTES, {})


class RunSevenWarnings(unittest.TestCase):
    """D-143 (run 7): nine of the ten warnings left on the corrected deck were false, and dropped cards raised none."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_run7_')
        self.inputs = Path(self.tmp.name) / 'inputs'
        (self.inputs / 'tables').mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def note(self, text):
        return {'slide_number': 1, 'slide_id': 's1', 'word_jobs': {'annotations': [{'text': text}]}}

    def test_decades_and_rounded_ranges(self):
        tokens = validate_spec.unit_quantities
        self.assertEqual(tokens('lower than those in their 30s–40s'), [])
        self.assertEqual(tokens('adults aged 30s to 40s face 12% risk'), ['12'])
        self.assertEqual(tokens('a wait of 40s for 30% of calls'), ['40', '30'])
        self.assertEqual(validate_spec.approx_tokens('high (around 50–70%), about 46%, ≈ +17 pp'), {'50', '70', '46', '17'})
        self.assertEqual(validate_spec.approx_tokens('khoảng 40 đến 60 xe, đúng 12 xe'), {'40', '60'})

        def warns(source, shown):
            brief = {'decision_units': [{'id': 'u', 'kind': 'claim', 'critical': True, 'text': source}]}
            return validate_spec.compile_fidelity_warnings(brief, {'unit_map': [{'unit': 'u', 'slides': [1]}]}, [self.note(shown)], 'en')
        self.assertEqual(warns('Support is high (around 50–70%).', 'Coalition owners 52.5%, Labour renters 71.0%'), [])
        self.assertEqual(len(warns('Support is high (around 50–70%).', 'Coalition owners 52.5%, Labour renters 81.0%')), 2)  # 70 is gone, 50 stands alone
        self.assertEqual(len(warns('Support reaches 70%.', 'Labour renters 71.0%')), 1)  # the source did not round
        self.assertIn('states it as exact', warns('Support is around 70%.', 'Support is 70%')[0])

    def test_shares_are_traced_to_the_cited_table(self):
        (self.inputs / 'tables/t1.csv').write_text('group,share\nMortgagor,32.1\nRenter,0.2964\n', encoding='utf-8')
        (self.inputs / 'tables/other.csv').write_text('group,share\nOwner,28.6\n', encoding='utf-8')
        resolver = validate_spec.SourceResolver(self.inputs)
        numbers = validate_spec.cited_table_numbers({'word_jobs': {'source_footnote': 'Source: survey; t1.csv.'}}, resolver)
        held = lambda phrase, lang='en': validate_spec.in_cited_table(phrase, numbers, lang)  # noqa: E731
        self.assertTrue(held('32.1%') and held('29.6%') and held('32,1%', 'vi'))
        for phrase in ('32.4%', '28.6%', '32%', 'a third'):  # wrong, in an uncited table, too coarse to trace, no figure
            self.assertFalse(held(phrase), phrase)
        self.assertEqual(validate_spec.cited_table_numbers({'word_jobs': {'source_footnote': 'Source: survey.'}}, resolver), [])
        refs = {'table_spec': {'rows': [{'source_cell_ref': 'tables/other.csv!R2C2'}]}}
        self.assertIn(28.6, validate_spec.cited_table_numbers(refs, resolver))

    def test_a_recorded_omission_is_recounted_for_a_selection_too(self):
        rows = ['term,estimate,p'] + [f't{i},{i + 1}.5,{0.01 if i < 4 else 0.4}' for i in range(10)]
        (self.inputs / 'm.csv').write_text('\n'.join(rows) + '\n', encoding='utf-8')

        def warns(said):
            slide = {'slide_id': 's1', 'claim_evidence_contract': {'estimates_left_out': said} if said else {}, 'visual_spec': {'panels': [
                {'metric_kind': 'model_estimate', 'series': [{'data_points': [{'source_cell_ref': f'm.csv!R{r}C2'} for r in (2, 3, 4)]}]}]}}
            return validate_spec.estimates_left_out_warnings([slide], validate_spec.SourceResolver(self.inputs))
        self.assertEqual(warns({'count': 7, 'significant': 1, 'reason': 'space'}), [])
        self.assertIn('has 7 and 1', warns({'count': 7, 'significant': 0, 'reason': 'space'})[0])
        self.assertEqual(warns(None), [])

    def test_cards_of_the_approved_plan(self):
        body = ('## 5. Checkpoint G3\n\n| Slide # | Final `Takeaway Title` | Selected Option & Layout |\n|---|---|---|\n'
                '| 8 | **Engage.** | `statement_or_transition`, `cards: 2` |\n| 9 | **Method.** | `data_table`, `values: 1` |\n')
        slide = {'slide_id': 's8', 'slide_number': 8, 'layout_spec': {'layout_type': 'statement_or_transition'}, 'word_jobs': {
            'takeaway_title': {'text': 'Engage.'}, 'implementation_steps': [{'title': 'A'}, {'title': 'B'}]}}
        chart = {'slide_id': 's9', 'slide_number': 9, 'layout_spec': {'layout_type': 'data_table'}, 'word_jobs': {'takeaway_title': {'text': 'Method.'}},
                 'visual_spec': {'panels': [{'series': [{'data_points': [{'value': 1}]}]}]}}
        drift = lambda: validate_spec.plan_drift_warnings(body, [slide, chart])  # noqa: E731
        self.assertEqual(drift(), [])
        slide['word_jobs']['recommendation_callout'] = {'text': 'Pivotal middle group.'}
        self.assertIn('the plan had 2 card(s) or strip(s) of text, not 3', drift()[0])
        contract = slide['claim_evidence_contract'] = {'plan_change': 'New title. Owner: "đồng ý".'}
        self.assertEqual(len(drift()), 1)  # the recorded change says nothing about the extra card
        contract['plan_change'] = 'Added a callout. Owner: "đồng ý".'
        self.assertEqual(drift(), [])

    def test_points_axis_and_dark_titles(self):
        self.assertTrue(all(validate_spec.POINTS_UNIT_RE.search(t) for t in ('effects (pp, 95% CIs)', 'percentage points', 'điểm phần trăm')))
        self.assertIsNone(validate_spec.POINTS_UNIT_RE.search('opportunity, applied (95% CIs)'))
        spec = yaml.safe_load((ROOT / '50_evals/runs/bench_en_nurse_staffing/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        ids = pptx_renderer.key_slide_ids(spec)
        slide = next(s for s in spec['slides'] if s['slide_id'] in ids)
        light = next(s for s in spec['slides'] if s['slide_id'] not in ids)
        for s in (slide, light):
            title = s['word_jobs']['takeaway_title']
            title['color_tie_spans'] = [{'substring': title['text'].split()[0], 'color_hex': '#F3F4F6'}]
        res = validate_spec.validate_slide_spec_dict(spec, 't', ROOT / '50_evals/runs/bench_en_nurse_staffing')
        hits = [m for m in res['errors'] if 'G4.6 / WCAG' in m]
        self.assertEqual([m.split('.')[0] for m in hits], [light['slide_id']], hits)


class G3Draft(ApprovedPlanRows, unittest.TestCase):
    """D-144 (run 7): the owner approved a G3 table whose charts could not be drawn, and one left significant rows out."""
    PLAN = {1: ('**Biểu đồ thanh ngang', '`horizontal_bar_chart`, `values: 3`, `cards: 1` '), 2: ('**Biểu đồ thanh ngang', '`horizontal_bar_chart`, `values: 6`, `cards: 1` '),
            3: ('**Biểu đồ thanh ngang', '`horizontal_bar_chart`, `values: 3`, `cards: 1` '), 4: ('**Biểu đồ đường', '`line_chart`, `values: 12`, `cards: 1` ')}

    def setUp(self):
        super().setUp()
        for n, (text, names) in self.PLAN.items():
            self.plan_row(n, text, names + text)
        spec = self.spec()
        keep = ('slide_number', 'arc_stage', 'layout_spec', 'word_jobs', 'visual_spec', 'table_spec')
        self.draft = {'slides': [{k: s[k] for k in keep if k in s} for s in spec['slides'] + spec['appendix_slides'] if s.get('visual_spec') or s.get('table_spec')]}
        cells = validate_spec.shown_values(self.part(6))
        self.plan_row(6, '**Bảng hai mốc', (f'`values: {cells}` ' if cells else '') + '**Bảng hai mốc')
        self.story_path = self.work / 'artifacts/storyline.md'
        env = patch.dict('os.environ', {'DATA_STORY_SLIDE_DECK_RENDERER': 'none'})
        env.start()
        self.addCleanup(env.stop)

    def part(self, n):
        return next(s for s in self.draft['slides'] if s['slide_number'] == n)

    def save(self):
        (self.work / 'artifacts/g3_draft.yaml').write_text(yaml.safe_dump(self.draft, allow_unicode=True, sort_keys=False), encoding='utf-8')

    def errors(self):
        self.save()
        return g3_draft.check_draft(self.work)[1]

    def stamp(self):
        return deckctl.cmd_stamp(self.story_path, 'G3', 'Owner')

    def test_stamp_needs_a_drawn_draft(self):
        self.assertEqual(self.stamp(), 1)  # no draft
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.stamp(), 1)  # fits, but nobody has seen it drawn
        self.assertEqual(g3_draft.cmd_draft(self.work), 0)
        status = json.loads((self.work / 'renders/g3_draft/draft_status.json').read_text(encoding='utf-8'))
        self.assertEqual((status['images'], status['errors']), ([], []))
        self.assertIn('No slide renderer found', status['no_images_reason'])
        deck = pptx_renderer.Presentation(str(self.work / 'renders/g3_draft/draft.pptx'))
        self.assertGreaterEqual(len(deck.slides), 5)
        self.assertEqual(self.stamp(), 0)
        self.part(1)['word_jobs']['chart_title'] = 'Chi phí năm nay'
        self.save()
        self.assertEqual(self.stamp(), 1)  # changed after the images
        self.assertEqual(g3_draft.cmd_draft(self.work), 0)
        self.assertEqual(self.stamp(), 0)
        self.assertFalse((self.work / 'artifacts/slide_spec.yaml').read_text(encoding='utf-8') == '')

    def test_images_carry_the_slide_number(self):
        self.draft['slides'] = [self.part(4), self.part(6), self.part(2)]
        self.save()
        spec = g3_draft.load_draft(self.work)[0]

        def fake(deck, folder):
            for i in range(1, 4):
                (folder / f'slide_{i:02d}.png').write_bytes(str(i).encode())
        with patch('render_qa_pngs.render_qa_pngs', fake):
            self.assertEqual(g3_draft.draw_draft(self.work, spec), (['slide_04.png', 'slide_02.png', 'slide_06.png'], None))
        self.assertEqual((self.work / 'renders/g3_draft/slide_06.png').read_bytes(), b'3')

    def test_plan_and_draft_are_the_same_exhibit(self):
        self.part(2)['visual_spec']['panels'][0]['series'][0]['data_points'].pop()
        self.part(3)['word_jobs'].pop('recommendation_callout')
        self.plan_row(4, '`line_chart`, `values: 12`, ', '`slopegraph`, ')
        self.draft['slides'] = [s for s in self.draft['slides'] if s['slide_number'] != 1]
        e = ' '.join(self.errors())
        for part in ('slide 1 [G3 / D-144]: the plan has an exhibit, the draft has none', '`values: 6` in the plan, but the draft shows 5', '`cards: 1` in the plan, but the draft shows 0',
                     'chart line_chart in the draft, slopegraph in the plan', 'write `values: 12` in the plan'):
            self.assertIn(part, e)

    def test_a_chart_without_room_for_its_labels(self):
        panel = self.part(2)['visual_spec']['panels'][0]
        panel['chart_family'] = 'dot_whisker_chart'
        self.plan_row(2, '`horizontal_bar_chart`', '`dot_whisker_chart`')
        names = {c: f'{c} qua trung tâm thành phố và bến xe' for c in [d['category'] for d in panel['series'][0]['data_points']]}
        for d in panel['series'][0]['data_points']:
            d['category'] = names[d['category']]
        for key in ('categories',):
            if panel['x_axis'].get(key):
                panel['x_axis'][key] = [names.get(c, c) for c in panel['x_axis'][key]]
        self.assertTrue(any('slide_02' in e and 'ategory labels do not fit' in e for e in self.errors()), self.errors())
        self.assertEqual(g3_draft.cmd_draft(self.work), 1)
        self.assertEqual(self.stamp(), 1)

    def test_wrong_number_schema_and_yaml(self):
        point = self.part(1)['visual_spec']['panels'][0]['series'][0]['data_points'][0]
        point['value'] += 1
        self.assertTrue(any('[G4.9]' in e and 'slide_01' in e for e in self.errors()))
        self.part(1)['visual_spec']['panels'][0].pop('chart_family')
        self.assertTrue(any("'chart_family' is a required property" in e for e in self.errors()))
        (self.work / 'artifacts/g3_draft.yaml').write_text('slides: [', encoding='utf-8')
        self.assertEqual(g3_draft.cmd_draft(self.work), 2)

    def test_a_table_past_its_space(self):
        table = self.part(6)['table_spec']
        rows = table['rows']
        table['rows'] = [{**copy.deepcopy(rows[0]), 'row_id': f'r{i}'} for i in range(14)]
        self.assertTrue(any('slide_06: table needs' in e for e in self.errors()))
        spec = self.spec()
        spec['appendix_slides'][0]['table_spec']['rows'] = table['rows']
        spec['deck_meta']['design_system'] = 'editorial'  # what the draft uses
        res = validate_spec.validate_slide_spec_dict(spec, 't', self.work)
        self.assertTrue(any('[PAT-VIS-006 / D-144]' in w and 'table needs' in w for w in res['warnings']))  # before the build, too

    def test_labels_of_two_series_at_one_point(self):
        spec = yaml.safe_load((ROOT / '50_evals/runs/bench_en_coffee_two_tier/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))
        hits = lambda: [m for level, m in pptx_renderer.category_label_issues(spec) if level == 'labels']
        self.assertEqual(hits(), [])  # two series start at 140: one label to the reader
        panel = next(p for p in spec['slides'][2]['visual_spec']['panels'] if p['panel_id'] == 'panel_roles')
        point = next(s for s in panel['series'] if s['series_name'] == 'Shift supervisors')['data_points'][0]
        point.update(value=141.0, formatted_label='141')
        self.assertEqual(len(hits()), 1)
        self.assertIn('print over each other at Plan', hits()[0])

    def test_the_draft_follows_the_rules_of_the_build(self):
        """D-151: the owner approved greys and bold phrases that `validate` refused after G3."""
        jobs, series = self.part(2)['word_jobs'], self.part(3)['visual_spec']['panels'][0]['series'][0]
        self.assertEqual(self.errors(), [])
        words = str(jobs['recommendation_callout']['text']).split()
        jobs['recommendation_callout']['color_tie_spans'] = [{'substring': words[i], 'color_hex': '#1F2937', 'bold': True, 'linked_series_or_category': 'x'} for i in (0, -1)]
        series.update(visual_role='context_greyscale', color_hex='#A9A9A9')
        for dp in series['data_points']:
            dp.pop('point_color_override_hex', None)
            dp.pop('point_visual_role_override', None)
        e = self.errors()
        self.assertTrue(any(x.startswith('slide_02.recommendation_callout [PRIN-DSN-008]: 2 bold') for x in e), e)
        self.assertTrue(any('[G4.5]' in x and x.startswith('slide_03.') for x in e), e)
        self.assertFalse([x for x in e if 'claim_evidence_contract' in x or 'render_mode' in x or 'Schema' in x], e)
        self.assertEqual(self.stamp(), 1)

    def test_a_plan_without_charts_needs_no_draft(self):
        text = self.story_path.read_text(encoding='utf-8')
        start = validate_spec.G3_SECTION_RE.search(text).start()
        self.story_path.write_text(text[:start] + re.sub(r'`(horizontal_bar_chart|line_chart|data_table)`', 'bảng', text[start:]), encoding='utf-8')
        self.assertEqual(self.stamp(), 0)

    def test_colours_and_sizes_follow_the_brief(self):
        meta = g3_draft.draft_deck_meta({'delivery_metadata': {'delivery_mode': 'standalone', 'deck_language': 'vi'}, 'brand_profile': {'palette': {'colour_kit': 'blue'}}}, {})
        self.assertEqual((meta['delivery_mode'], meta['deck_language'], meta['theme_palette']['two_tier_accent']['primary_focal_hex'].upper()), ('standalone', 'vi', '#2B5C8F'))
        brand = {'brand_profile': {'palette': {'colour_kit': 'brand', 'focal_accent_primary_hex': '#123456'}}}
        self.assertEqual(g3_draft.draft_deck_meta(brand, {})['theme_palette']['two_tier_accent']['primary_focal_hex'], '#123456')


class MarketplaceBranch(unittest.TestCase):
    """D-117: the one-file `marketplace` branch that Claude Code on Windows can add."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location('pai_publish', ROOT / '50_evals/scripts/publish_public.py')
        self.pub = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.pub)
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_mkt_')
        self.repo = Path(self.tmp.name)
        manifest = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
        (self.repo / '.claude-plugin').mkdir()
        (self.repo / '.claude-plugin/marketplace.json').write_text(json.dumps(manifest), encoding='utf-8')
        for args in (['init', '-q', '-b', 'main'], ['config', 'user.name', 't'], ['config', 'user.email', 't@users.noreply.github.com'],
                     ['remote', 'add', 'origin', 'git@github.com:owner/repo.git'], ['add', '-A'], ['commit', '-q', '-m', 'main']):
            self.pub.git(args, self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def test_branch_holds_only_the_manifest_with_a_git_subdir_source(self):
        main_head = self.pub.git(['rev-parse', 'HEAD'], self.repo)
        with contextlib.redirect_stdout(io.StringIO()):
            self.pub.update_marketplace_branch(self.repo, 'publish 1')
        files = self.pub.git(['ls-tree', '-r', '--name-only', 'marketplace'], self.repo).splitlines()
        self.assertEqual(sorted(files), ['.claude-plugin/marketplace.json', 'README.md'])
        branch = json.loads(self.pub.git(['show', 'marketplace:.claude-plugin/marketplace.json'], self.repo))
        main = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
        self.assertEqual(branch['name'], main['name'])
        self.assertEqual([p['name'] for p in branch['plugins']], [p['name'] for p in main['plugins']])
        self.assertEqual(branch['plugins'][0]['source'], {'source': 'git-subdir', 'url': 'https://github.com/owner/repo.git', 'path': '40_plugin'})
        self.assertIn('https://github.com/owner/repo.git#marketplace', self.pub.git(['show', 'marketplace:README.md'], self.repo))
        self.assertEqual(self.pub.git(['rev-parse', 'HEAD'], self.repo), main_head)  # main is not touched
        tip = self.pub.git(['rev-parse', 'marketplace'], self.repo)
        with contextlib.redirect_stdout(io.StringIO()):
            self.pub.update_marketplace_branch(self.repo, 'publish 2')  # manifest unchanged: no new commit
        self.assertEqual(self.pub.git(['rev-parse', 'marketplace'], self.repo), tip)

    def test_https_url(self):
        self.assertEqual(self.pub.https_url('git@github.com:o/r.git'), 'https://github.com/o/r.git')
        self.assertEqual(self.pub.https_url('https://github.com/o/r'), 'https://github.com/o/r.git')
        with self.assertRaises(SystemExit):
            self.pub.https_url('/local/path')


class PrimaryEstimateAndResearchClimax(CoffeeWorkspace, unittest.TestCase):
    """D-118 / D-119 (feedback items 4, 5): the primary estimate may be focal when uncertain; a research briefing
    peaks on its principal finding, not on an invented cost."""

    def uncertain_focal(self, spec, slide=0, flag=False, interval=True):
        sl = spec['slides'][slide]
        panel = sl['visual_spec']['panels'][0]
        panel['metric_kind'] = 'model_estimate'
        dp = next(d for ser in panel['series'] for d in ser['data_points'] if d.get('point_visual_role_override') == 'focal_primary_tier1'
                  or (ser.get('visual_role') == 'focal_primary_tier1' and not d.get('point_visual_role_override')))
        dp['significant'] = False
        if interval:
            lo, hi = panel['y_axis']['min'], panel['y_axis']['max']
            dp['ci_low'], dp['ci_high'] = max(dp['value'] - 1, lo), min(dp['value'] + 1, hi)
        if flag:
            sl.setdefault('claim_evidence_contract', {})['answers_primary_question'] = True
        return sl

    def d119(self, spec):
        res = validate_spec.validate_slide_spec_dict(spec, 't', self.work)
        return [e for e in res['errors'] if 'D-119' in e], [w for w in res['warnings'] if 'D-119' in w]

    def set_title(self, sl, text):
        sl['word_jobs']['takeaway_title']['text'] = text
        sl['word_jobs']['takeaway_title']['color_tie_spans'] = []

    def test_unflagged_uncertain_focal_estimate_is_an_error(self):
        spec = self.spec()
        self.uncertain_focal(spec)
        errs, _ = self.d119(spec)
        self.assertEqual(len(errs), 1)
        self.assertIn('answers_primary_question', errs[0])
        self.assertEqual(self.d119(self.spec()), ([], []))  # the benchmark itself is untouched

    def test_flagged_primary_estimate_needs_its_interval(self):
        spec = self.spec()
        self.uncertain_focal(spec, flag=True, interval=False)
        errs, _ = self.d119(spec)
        self.assertTrue(any('draw its interval' in e for e in errs), errs)

    def test_flagged_hedged_primary_estimate_passes_and_unhedged_title_warns(self):
        # the feedback's case: the primary answer is uncertain; the title must say so
        spec = self.spec()
        sl = self.uncertain_focal(spec, flag=True)
        self.set_title(sl, 'The new menu may have lifted weekday sales, but the range includes no change.')
        self.assertEqual(self.d119(spec), ([], []))
        self.set_title(sl, 'The new menu lifted weekday sales across every store.')
        errs, warns = self.d119(spec)
        self.assertEqual(errs, [])
        self.assertTrue(any('uncertainty wording' in w for w in warns))
        self.set_title(sl, 'Thực đơn mới có thể đã tăng doanh số ngày thường, nhưng chưa rõ.')
        self.assertEqual(self.d119(spec), ([], []))

    def test_two_primary_slides_warn(self):
        spec = self.spec()
        for i in (0, 1):
            spec['slides'][i].setdefault('claim_evidence_contract', {})['answers_primary_question'] = True
        _, warns = self.d119(spec)
        self.assertTrue(any('2 slides set `answers_primary_question`' in w for w in warns))

    def storyline_errors(self, objective, **climax):
        path = self.work / 'artifacts/storyline.md'
        fm, body, _ = validate_spec.parse_markdown_frontmatter(path)
        fm['narrative_architecture']['climax_design'] = dict({'slide_numbers': [2]}, **climax)
        path.write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + '---' + body, encoding='utf-8')
        brief = self.work / 'artifacts/context_brief.md'
        bfm, _, _ = validate_spec.parse_markdown_frontmatter(brief)
        self.set_brief(action_contract=dict(bfm.get('action_contract') or {}, objective=objective))
        return [e for e in validate_spec.validate_storyline(path)['errors'] if 'G2.2' in e]

    def test_research_climax_needs_no_cost_or_cause(self):
        finding = {'principal_finding': 'Applicants struggle most when asked for additional documents.',
                   'applies_to': 'Firms that used the procedure in the survey year.',
                   'open_question': 'The survey did not establish why.'}
        self.assertEqual(self.storyline_errors('shared_understanding', **finding), [])
        missing = self.storyline_errors('shared_understanding', principal_finding=finding['principal_finding'])
        self.assertTrue(missing and 'applies_to' in missing[0] and 'open_question' in missing[0], missing)
        # a decision deck keeps both peaks
        self.assertTrue(self.storyline_errors('decision', human_or_operational_peak='Staff quit.'))
        self.assertEqual(self.storyline_errors('decision', human_or_operational_peak='Staff quit.', financial_or_strategic_peak='$2M a year.'), [])


class QaCoverage(unittest.TestCase):
    """D-118 (feedback items 8, 9): QA covers every deck of the last build and says per check what passed, failed or did not run."""

    def setUp(self):
        import html_qa
        self.tmp = tempfile.TemporaryDirectory(prefix='pai_qa_cov_')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name) / 'workspace'
        shutil.copytree(ROOT / '50_evals/runs/bench_en_nurse_staffing', self.work)
        self.spec_path = self.work / 'artifacts/slide_spec.yaml'
        self.spec = yaml.safe_load(self.spec_path.read_text(encoding='utf-8'))
        self.spec['g4_review_audit']['status'] = 'pending'
        self.save()
        for p in (
            patch.dict('os.environ', {'DATA_STORY_SLIDE_DECK_RENDERER': 'none'}),
            patch.object(html_qa, 'find_browsers', return_value=[]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            p.__enter__()
            self.addCleanup(p.__exit__, None, None, None)

    def save(self):
        self.spec_path.write_text(yaml.safe_dump(self.spec, allow_unicode=True), encoding='utf-8')

    def build(self, live_reveal=True):
        self.assertEqual(deckctl.cmd_build(self.work, live_reveal, skip_qa=True, fixture=True), 0)

    def status(self):
        return json.loads((self.work / 'renders/qa_status.json').read_text(encoding='utf-8'))

    def test_live_reveal_deck_is_checked_and_reported(self):
        self.build()
        self.assertEqual(deckctl.cmd_qa(self.work), 0)
        files = self.status()['files']
        self.assertEqual(set(files), {'presentation.pptx', 'presentation_live_reveal.pptx', 'presentation.html'})
        reveal = files['presentation_live_reveal.pptx']
        self.assertEqual({k: v['status'] for k, v in reveal.items()}, {
            'spec_digest': 'passed', 'typography': 'passed', 'reveal_plan': 'passed', 'render': 'not_run', 'text_bounds': 'not_run'})
        # without PowerPoint the handoff can say exactly what did not run, and why
        self.assertIn('neither PowerPoint nor LibreOffice', reveal['render']['reason'])
        self.assertEqual(files['presentation.pptx']['render']['render_source'], 'pillow_preview')
        self.assertEqual(files['presentation.html']['html_qa']['status'], 'not_run')
        self.assertEqual(self.status()['exit_code'], 0)

    def test_reveal_deck_with_incomplete_last_step_warns(self):
        steps = next(s for s in self.spec['slides'] if s['slide_id'] == 'slide_03')['progressive_reveal']['reveal_steps']
        steps[-1].update(show_annotations=False, show_recommendation_callout=False)
        self.save()
        self.build()
        self.assertEqual(deckctl.cmd_qa(self.work), 0)
        plan = self.status()['files']['presentation_live_reveal.pptx']['reveal_plan']
        self.assertEqual((plan['status'], plan['warnings']), ('passed', 1))

    def test_reveal_step_that_adds_nothing_warns(self):
        """Run 4: slide 2's first and second beats rendered the same, and the reveal check passed."""
        steps = next(s for s in self.spec['slides'] if s['slide_id'] == 'slide_03')['progressive_reveal']['reveal_steps']
        steps[0].update({k: copy.deepcopy(steps[1][k]) for k in ('visible_panel_ids', 'visible_series_roles', 'show_annotations', 'show_recommendation_callout')})
        self.save()
        self.build()
        self.assertEqual(deckctl.cmd_qa(self.work), 0)
        plan = self.status()['files']['presentation_live_reveal.pptx']['reveal_plan']
        self.assertEqual((plan['status'], plan['warnings']), ('passed', 1))
        import pptx_qa
        out = self.work / 'output'
        _, warnings = pptx_qa.reveal_plan_findings(out / 'presentation.pptx', out / 'presentation_live_reveal.pptx', self.spec)
        self.assertIn('reveal step 2 looks the same as step 1', warnings[0])

    def test_reveal_panel_keeps_focal_for_its_beat(self):
        """Run 4: a point-level focal override showed in the grey beat, and a listed panel with only a focal series showed it in colour."""
        meta = {'theme_palette': {'greyscale_baseline': {'context_series_hex': '#999999'}}}
        mixed = {'series': [{'series_name': 'Estimate', 'visual_role': 'context_greyscale', 'color_hex': '#999999', 'data_points': [
            {'category': 'Q1', 'point_visual_role_override': 'focal_primary_tier1', 'point_color_override_hex': '#D95F02'}, {'category': 'Q2'}]}]}
        beat1, roles = pptx_renderer.reveal_panel(mixed, ['context_greyscale'], meta)
        self.assertEqual(beat1['series'][0]['data_points'][0]['point_color_override_hex'], '#999999')
        self.assertEqual(roles, ['context_greyscale'])
        beat2, _ = pptx_renderer.reveal_panel(mixed, ['context_greyscale', 'focal_primary_tier1'], meta)
        self.assertEqual(beat2['series'][0]['data_points'][0]['point_color_override_hex'], '#D95F02')
        focal_only = {'series': [{'series_name': 'Gap', 'visual_role': 'focal_primary_tier1', 'color_hex': '#D95F02', 'data_points': [{'category': 'A'}]}]}
        grey, roles = pptx_renderer.reveal_panel(focal_only, ['context_greyscale'], meta)
        self.assertEqual((grey['series'][0]['visual_role'], grey['series'][0]['color_hex']), ('context_greyscale', '#999999'))
        two = {'series': [focal_only['series'][0], mixed['series'][0]]}
        self.assertEqual([s['series_name'] for s in pptx_renderer.reveal_panel(two, ['context_greyscale'], meta)[0]['series']], ['Estimate'])
        self.assertIs(pptx_renderer.reveal_panel(mixed, None, meta)[0], mixed)
        self.assertEqual(mixed['series'][0]['data_points'][0]['point_color_override_hex'], '#D95F02')   # the spec is not changed

    def test_reveal_deck_that_skips_steps_fails(self):
        import pptx_qa
        self.build()
        out = self.work / 'output'
        shutil.copy(out / 'presentation.pptx', self.work / 'flat.pptx')  # one slide per spec slide: no step expanded
        errors, _ = pptx_qa.reveal_plan_findings(out / 'presentation.pptx', self.work / 'flat.pptx', self.spec)
        self.assertEqual(len(errors), 1)
        self.assertIn('reveal plan gives', errors[0])

    def test_stale_reveal_deck_is_reported_and_target_fails(self):
        self.build()
        self.spec['deck_meta']['deck_title'] = 'Edited after the live build'
        self.save()
        self.build(live_reveal=False)  # the old reveal deck stays in output/ and in the build manifest
        self.assertEqual(deckctl.cmd_qa(self.work), 0)
        reveal = self.status()['files']['presentation_live_reveal.pptx']
        self.assertEqual(reveal['spec_digest']['status'], 'failed')
        self.assertEqual(reveal['render']['status'], 'not_run')
        self.assertEqual(deckctl.cmd_qa(self.work, Path('presentation_live_reveal.pptx')), 2)

    def test_recording_the_review_keeps_the_decks_current(self):
        """D-146, run 7: writing the owner's decision into the spec made the accepted deck stale."""
        self.build()
        html = (self.work / 'output/presentation.html').read_text(encoding='utf-8')
        self.spec['g4_review_audit']['status'] = 'agent_review_complete'
        self.spec['g4_review_audit']['human_g4'] = {'decision': 'accepted', 'approved_by': 'Owner', 'approved_at': '2026-12-19', 'owner_words': 'Accepted.'}
        self.spec['slides'][0]['claim_evidence_contract']['rendered_png_qa']['zero_text_overlap_or_clipping'] = False
        self.save()
        self.assertEqual(deckctl.cmd_qa(self.work), 0)
        files = self.status()['files']
        for name in ('presentation.pptx', 'presentation_live_reveal.pptx'):
            self.assertEqual(files[name]['spec_digest']['status'], 'passed')
        from spec_digest import deck_digest
        self.assertIn(f'name="slide-spec-sha256" content="{deck_digest(self.spec)}"', html)
        # a finish adjustment changes the slides, so the deck must be rebuilt
        self.spec['slides'][0]['finish'] = {'chart_height_in': 4.0}
        self.save()
        self.assertEqual(deckctl.cmd_qa(self.work), 2)
        self.assertEqual(self.status()['files']['presentation.pptx']['spec_digest']['status'], 'failed')

    def test_target_checks_only_that_file(self):
        self.build()
        self.assertEqual(deckctl.cmd_qa(self.work, Path('presentation_live_reveal.pptx')), 0)
        self.assertEqual(set(self.status()['files']), {'presentation_live_reveal.pptx'})
        self.assertEqual(deckctl.cmd_qa(self.work, Path('missing.pptx')), 2)

    def test_html_qa_without_screenshots_is_not_run(self):
        import html_qa
        self.build(live_reveal=False)
        report = self.work / 'renders/html/html_qa.json'

        def fake_qa(deck, out_dir):
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(json.dumps({'errors': [], 'slides': [{'index': 0, 'issues': ['no screenshot written']}]}), encoding='utf-8')
            return report

        with patch.object(html_qa, 'html_qa', side_effect=fake_qa):
            deckctl.cmd_qa(self.work)
        self.assertEqual(self.status()['files']['presentation.html']['html_qa']['status'], 'not_run')

    def test_html_screenshots_use_absolute_paths(self):
        # a relative --workspace made the browser write screenshots into its own folder
        import html_qa
        deck = self.work / 'output/presentation.html'
        deck.parent.mkdir(exist_ok=True)
        deck.write_text('<html></html>', encoding='utf-8')
        dom = '<script type="application/json" id="qa-report">' + json.dumps({'errors': [], 'slides': [{'index': 1, 'id': 's1', 'issues': []}]}) + '</script>'
        shots = []

        def fake_run(browser, url, extra, width, height, timeout_s=90, parent=None):
            if extra == ['--dump-dom']:
                return dom
            shots.append(extra[0].split('=', 1)[1])
            return ''

        with patch.object(html_qa, 'find_browsers', return_value=['browser.exe']), patch.object(html_qa, 'run_headless', side_effect=fake_run):
            cwd = Path.cwd()
            import os
            os.chdir(self.work.parent)
            try:
                html_qa.html_qa(Path('workspace/output/presentation.html'), Path('workspace/renders/html'))
            finally:
                os.chdir(cwd)
        self.assertTrue(shots and all(Path(s).is_absolute() for s in shots))


class SourceTraceBenchmark(CompileWorkspace, unittest.TestCase):
    """D-145: one list of what the source says, then one comparison of the final words with it."""
    RUN = ROOT / '50_evals/runs/bench_vi_xe_dien_compile'

    def deckctl(self, *args):
        out = io.StringIO()
        with patch.object(sys, 'argv', ['deckctl.py', *args]), contextlib.redirect_stdout(out):
            code = deckctl.main()
        return code, out.getvalue()

    def stamp(self, name, gate):
        return self.deckctl('stamp', '--artifact', str(self.work / 'artifacts' / name), '--gate', gate, '--approved-by', 'Test')

    def test_every_statement_has_a_place(self):
        self.brief(lambda f: f['decision_units'].remove(self.unit(f, 'price_gate')))
        w = self.warns('G1')
        self.assertEqual(len(w), 1, w)
        self.assertIn("1 statement(s) of 'Điểm kiểm tra'", w[0])
        self.assertIn('Hằng quý', w[0])
        code, out = self.stamp('context_brief.md', 'G1')
        self.assertEqual(code, 1, out)
        self.assertIn('not stamped', out)
        self.brief(lambda f: f['source_left_out'].append({'source_location': 'source_report.md!Điểm kiểm tra', 'text': 'Hằng quý'}))
        self.assertTrue(any('the `reason`' in x for x in self.warns('G1')))
        self.brief(lambda f: f['source_left_out'][-1].update(reason='x', text='Hằng tháng'))
        self.assertTrue(any("'Hằng tháng' is not in" in x for x in self.warns('G1')))
        self.brief(lambda f: f['source_left_out'][-1].update(text='Hằng quý'))
        self.assertEqual(self.warns('G1'), [])
        self.assertEqual(self.stamp('context_brief.md', 'G1')[0], 0)

    def test_every_comparison_is_tested(self):
        def check(f, unit):
            return next(c for c in f['claim_checks'] if c['unit'] == unit)

        self.story(lambda f: f['claim_checks'].remove(check(f, 'outsourcing')))
        self.assertTrue(any("'outsourcing' compares" in x for x in self.warns('G2')))
        code, out = self.stamp('storyline.md', 'G2')
        self.assertEqual(code, 1, out)
        self.story(lambda f: (f['claim_checks'].append({'unit': 'outsourcing', 'claim': 'tốn hơn xe điện 0,8 tỷ đồng', 'rows': ['option_cost.csv!R9C2'], 'verdict': 'supported'})))
        w = self.warns('G2')
        self.assertTrue(any('no number at option_cost.csv!R9C2' in x for x in w), w)
        self.assertTrue(any('cite the table rows' in x for x in w), w)
        self.story(lambda f: check(f, 'outsourcing').update(rows=['option_cost.csv!R2C2:R3C2'], verdict='weak'))
        self.assertTrue(any("'weak' needs the owner" in x for x in self.warns('G2')))
        self.story(lambda f: check(f, 'outsourcing').update(owner_decision='Giữ nguyên câu này.'))
        self.assertEqual(self.warns('G2'), [])
        self.assertEqual(self.stamp('storyline.md', 'G2')[0], 0)
        self.story(lambda f: check(f, 'outsourcing').update(claim='rẻ hơn xe điện'))
        self.assertTrue(any('quote the source' in x for x in self.warns('G2')))

    def test_the_document(self):
        code, out = self.deckctl('trace', '--workspace', str(self.work))
        self.assertEqual(code, 0, out)
        text = (self.work / 'artifacts/source_trace.md').read_text(encoding='utf-8')
        for part in ('15 statements: 10 in decision units, 5 left out', '10 decision units', 'option_cost.csv: R2C2 3.2', '## 3. Final words', '- None.'):
            self.assertIn(part, text)
        self.brief(lambda f: f.update(entry='greenfield'))
        self.assertEqual(self.deckctl('trace', '--workspace', str(self.work))[0], 2)

    def test_words_of_the_making_stay_off_the_slides(self):
        spec = self.spec()
        self.slide(spec, 3)['progressive_reveal'] = {'enabled': False, 'reveal_steps': [{'step_number': 1, 'speaker_notes': 'Số này theo decision unit và CSV.'}]}
        self.slide(spec, 4)['word_jobs']['source_footnote'] = 'Nguồn: price_sensitivity.csv; inputs/tables/README.md.'
        w = [x for x in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'how the deck was made' in x]
        self.assertEqual(len(w), 2, w)
        self.assertIn('inputs/tables/README.md', w[1])
        self.slide(spec, 4)['word_jobs']['source_footnote'] = 'Nguồn: price_sensitivity.csv.'
        w = [x for x in validate_spec.validate_slide_spec_dict(spec, 't', self.work)['warnings'] if 'how the deck was made' in x]
        self.assertEqual(len(w), 1, w)


class SourceTraceWords(unittest.TestCase):
    """D-145: the rules behind the list and the comparison, on the faults of run 7's first version."""

    def test_statements(self):
        text = ('# Title\n**Author:** Someone with a name\n## Findings\nStress is high (Biddle et al. 2024) among renters. The gap is n.s. in Labour areas.\n'
                'Who is under stress today?\n| a | b |\n*[Figure: prices over time, line chart]*\n- Target support to renters first.\n## References\nBiddle 2024, a long title here.\n')
        found, figures = source_trace.read_statements(text)
        self.assertEqual([s for _, s in found], ['Stress is high (Biddle et al. 2024) among renters.', 'The gap is n.s. in Labour areas.', 'Target support to renters first.'])
        self.assertEqual(figures, [('Findings', 'Figure: prices over time, line chart')])

    def test_comparing_sentences(self):
        en, vi = source_trace.COMPARES_RE['en'], source_trace.COMPARES_RE['vi']
        for text in ('They are more movable than outright owners.', 'Stress is highest among renters.', 'Both groups are fairly similar.'):
            self.assertTrue(en.search(text), text)
        for text in ('Lower-income households need support.', 'Most people agree with this plan.', 'At least 30 firms replied.'):
            self.assertFalse(en.search(text), text)
        for text in ('Xe điện rẻ nhất.', 'Chi phí thấp hơn xe xăng.'):
            self.assertTrue(vi.search(text), text)
        for text in ('Cần ít nhất ba tháng.', 'Đây là cách duy nhất.', 'Hơn nữa, giá đã giảm.'):
            self.assertFalse(vi.search(text), text)

    def test_claims_against_significance(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / 'inputs').mkdir()
            (work / 'inputs/gaps.csv').write_text('within,contrast,estimate_pp,p_value\nCoalition,Mortgagor vs Owner,-3.1,0.45\nGreens,Mortgagor vs Owner,2.8,0.60\nLabour,Mortgagor vs Owner,-13.9,0.0\n', encoding='utf-8')
            claims = {'movable': 'They are more movable than outright owners.', 'top': 'Labour has the largest gap.', 'same': 'The groups are not statistically different, with higher values for owners.'}
            brief = {'entry': 'compile', 'decision_units': [{'id': k, 'kind': 'claim', 'critical': True, 'source_location': 'a.md!X', 'text': t} for k, t in claims.items()]}
            checks = [{'unit': k, 'claim': t, 'rows': ['gaps.csv!R2C3:R4C3'], 'verdict': 'supported'} for k, t in claims.items()]
            stop, warns = source_trace.claim_check_issues({'claim_checks': checks}, brief, work)
            self.assertEqual((len(stop), warns), (1, []), stop)
            self.assertIn('2 of the 3 cited rows are not significant', stop[0])
            checks[0]['verdict'] = 'contradicted'
            self.assertEqual(len(source_trace.claim_check_issues({'claim_checks': checks}, brief, work)[0]), 1)
            story = {'claim_checks': checks, 'corrections': [{'old': 'They are more movable than outright owners', 'new': 'They are not more willing'}]}
            self.assertEqual(source_trace.claim_check_issues(story, brief, work), ([], []))

    def test_words_stronger_than_the_source(self):
        source = 'Target support to renters. Around half of renters are in stress. Adults answered the survey.'
        self.assertEqual(source_trace.stronger_words('Policy must target renters', source, 'en'), ['must'])
        self.assertEqual(source_trace.stronger_words('Policy must target renters', source + ' It must start now.', 'en'), [])
        self.assertEqual(source_trace.stronger_words('Chính sách phải nhắm vào người thuê', source, 'vi'), [])  # another language: compared by eye
        self.assertEqual(source_trace.stronger_words('Nên có ô bên phải', 'Nên chuyển đội xe sang xe điện.', 'vi'), [])
        self.assertEqual(source_trace.renamed_people('Voters back homebuilding', source, 'Australian adults', 'en'), ['Voters'])
        self.assertEqual(source_trace.renamed_people('Voters back homebuilding', source, 'Australian voters', 'en'), [])

    def test_dropped_approximation(self):
        unit = ['In the lowest quintile, around half are in stress, compared with about 12.5%.']
        self.assertEqual(source_trace.dropped_approximation('Half of renters face stress', unit, 'en'), 'around half')
        self.assertEqual(source_trace.dropped_approximation('Stress falls to 12.5% at the top', unit, 'en'), 'about 12.5')
        for title in ('Around half of renters face stress', 'Stress falls with income', 'Stress falls to 12.54%'):
            self.assertIsNone(source_trace.dropped_approximation(title, unit, 'en'), title)
        self.assertEqual(source_trace.dropped_approximation('Một nửa người thuê gặp khó', ['Khoảng một nửa người thuê gặp khó.'], 'vi'), 'Khoảng một nửa')

    def test_an_adverb_that_moved(self):
        source = 'Introduce these gradually, and pair them with support.'
        bad, good = ('card', 'Policies that may slow price growth gradually.'), ('notes', 'Third, gradually introduce price policies.')
        self.assertEqual([x[:2] for x in source_trace.moved_adverbs(source, [bad, good], 'en')], [('gradually', 'card')])

    def test_words_a_correction_took_out(self):
        c = {'old': 'Mortgagors are the pivotal middle group.', 'new': 'Mortgagors are a pivotal group.'}
        self.assertEqual(source_trace.replaced_words(c, '', 'en'), ['middle'])
        self.assertEqual(source_trace.replaced_words(c, 'Middle incomes differ.', 'en'), [])


class RealRunFixes(CompileWorkspace, unittest.TestCase):
    """D-151: four faults of the first deck an agent built with `draft` and `trace` (2026-12; the examples are made up)."""
    RUN = ROOT / '50_evals/runs/bench_vi_xe_dien_compile'

    @staticmethod
    def run_spec(name):
        return yaml.safe_load((ROOT / f'50_evals/runs/{name}/artifacts/slide_spec.yaml').read_text(encoding='utf-8'))

    @staticmethod
    def grouped(family):
        cats = ['Quận 1', 'Quận 3', 'Quận 5', 'Quận 7', 'Gò Vấp', 'Thủ Đức']
        rows = {'Giảm': [52.5, 40.9, 34.5, 18.8, 45.0, 41.0], 'Tăng': [12.4, 27.0, 33.8, 51.9, 17.4, 23.3]}
        return {'panel_id': 'p', 'chart_family': family, 'panel_chart_title': 'Tỷ lệ (%)', 'x_axis': {'categories': cats}, 'y_axis': {'min': 0, 'max': 60},
                'series': [{'series_name': n, 'visual_role': r, 'color_hex': c, 'direct_label_placement': 'bar_end',
                            'data_points': [{'category': k, 'value': v, 'formatted_label': f'{v}%'.replace('.', ',')} for k, v in zip(cats, rows[n])]}
                           for n, r, c in (('Giảm', 'focal_primary_tier1', '#12296B'), ('Tăng', 'context_greyscale', '#8C8C8C'))]}

    def test_grouped_bars_leave_room_for_their_labels(self):
        import html_qa
        for family in ('vertical_bar_chart', 'horizontal_bar_chart'):
            svg = html_renderer.render_svg_chart_panel(self.grouped(family), {}, {})
            self.assertGreater(svg.index('52,5%'), svg.rindex('<rect'), family)  # every label is drawn after every bar
            one = self.grouped(family)
            one['series'].pop()
            self.assertLess(html_renderer.render_svg_chart_panel(one, {}, {}).index('52,5%'), svg.rindex('<rect'))
        if not html_qa.find_browser():
            self.skipTest('no Edge, Chrome or Chromium on this computer')
        spec = self.run_spec('bench_en_coffee_two_tier')
        spec['appendix_slides'] = []
        slides = [s for s in spec['slides'] if (s.get('visual_spec') or {}).get('panels')][:1]
        slides.append(copy.deepcopy(slides[0]))
        for s, family in zip(slides, ('vertical_bar_chart', 'horizontal_bar_chart')):
            s['visual_spec']['panels'] = [self.grouped(family)]
            s['layout_spec']['layout_type'] = 'one_sided_right_text'
        slides[1]['slide_id'] = 'slide_02'
        spec['slides'] = slides
        found = lambda name: html_qa.findings(html_qa.html_qa(html_renderer.compile_html(spec, self.work / f'{name}.html'), self.work / name))
        self.assertEqual([f for f in found('good') if 'chart label' in f], [])
        with patch.object(html_renderer, 'group_share', lambda n: 0.3):
            bad = found('bad')
        self.assertTrue(any('chart label runs into a bar: "12,4%"' in f for f in bad), bad)
        self.assertTrue(any('chart labels print over each other: "34,5%" and "33,8%"' in f for f in bad), bad)

    def test_a_split_neutral_answer_is_one_bar(self):
        def series(name, value, **more):
            return {'series_name': name, 'color_hex': '#8C8C8C', 'visual_role': 'context_greyscale', 'data_points': [{'category': 'a', 'value': value}], **more}
        panel = {'chart_family': 'stacked_bar_chart', 'stack_mode': 'diverging', 'x_axis': {'categories': ['a']},
                 'series': [series('No', 20, diverging_side='negative'), series('Unsure', 31, diverging_side='neutral'), series('Yes', 49, diverging_side='positive')]}
        spans = lambda p: sorted(s[:2] for s in html_renderer.stack_model(p)['rows'][0]['segments'])
        self.assertEqual(spans(panel), [(-35.5, -15.5), (-15.5, 15.5), (15.5, 64.5)])
        self.assertEqual(spans({**panel, 'stack_mode': 'count', 'series': [series('Up', 50), series('Down', -50)]}), [(-50, 0), (0, 50)])  # two series of one colour stay two bars

    def test_a_click_never_resizes_the_chart(self):
        from pptx import Presentation
        for name in ('bench_en_nurse_staffing', 'bench_en_software_1plus4'):
            deck = Presentation(str(pptx_renderer.compile_pptx(self.run_spec(name), self.work / f'{name}.pptx', expand_reveal=True)))
            seen, clicks = {}, {}
            for page in deck.slides:
                title = next((sh.text_frame.text for sh in page.shapes if sh.name == 'pai:takeaway_title'), '')
                clicks[title] = clicks.get(title, 0) + 1
                for sh in page.shapes:
                    if not sh.has_chart:
                        continue
                    xml = sh.chart._chartSpace.xml
                    plot = re.search(r'<c:plotArea>.*?<c:manualLayout>(.*?)</c:manualLayout>', xml, re.S)
                    scale = tuple(re.findall(r'<c:(?:max|min) val="([^"]+)"', xml))
                    seen.setdefault((title, sh.left, sh.top), set()).add((sh.width, sh.height, tuple(re.findall(r'val="([\d.]+)"', plot.group(1))), scale))
            self.assertGreater(max(clicks.values()), 1)
            self.assertEqual({k: v for k, v in seen.items() if len(v) > 1}, {}, name)

    def test_cards_keep_their_place_between_clicks(self):
        spec = self.run_spec('bench_en_nurse_staffing')
        slide = next(s for s in spec['slides'] if s['layout_spec']['layout_type'] == 'small_multiples_grid')
        panels = [p['panel_id'] for p in slide['visual_spec']['panels']]
        roles = ['context_greyscale', 'focal_secondary_tier2', 'focal_primary_tier1']
        step = lambda n, ann, rec: {'step_number': n, 'visible_panel_ids': panels, 'visible_series_roles': roles, 'show_annotations': ann,
                                    'show_recommendation_callout': rec, 'speaker_notes': 'x'}
        slide['word_jobs']['annotations'] = slide['word_jobs'].get('annotations') or [{'text': 'A note.'}]
        slide['word_jobs']['recommendation_callout'] = {'text': 'Act on retention first.'}
        slide['progressive_reveal'] = {'enabled': True, 'reveal_steps': [step(1, False, False), step(2, True, False), step(3, True, True)]}
        from pptx import Presentation
        spec['slides'], spec['appendix_slides'] = [slide], []
        deck = Presentation(str(pptx_renderer.compile_pptx(spec, self.work / 'c.pptx', expand_reveal=True)))
        pages = [p for p in deck.slides if any(sh.has_chart for sh in p.shapes)]
        cards = [[(sh.name, sh.left, sh.top, sh.width, sh.height) for sh in p.shapes if sh.name in ('pai:annotation', 'pai:callout')] for p in pages]
        self.assertEqual([len(c) for c in cards], [0, len(slide['word_jobs']['annotations']), len(slide['word_jobs']['annotations']) + 1])
        self.assertEqual(cards[2][:len(cards[1])], cards[1])

    def test_a_second_grey_in_a_stack(self):
        spec = self.run_spec('bench_en_software_1plus4')
        slide = next(s for s in spec['slides'] if any(p['chart_family'] == 'stacked_bar_chart' for p in (s.get('visual_spec') or {}).get('panels') or []))
        panel = next(p for p in slide['visual_spec']['panels'] if p['chart_family'] == 'stacked_bar_chart')
        grey = spec['deck_meta']['theme_palette']['greyscale_baseline']['context_series_hex']
        mode = 'standalone' if spec['deck_meta']['delivery_mode'] == 'standalone' else 'live'
        extra = copy.deepcopy(next(s for s in panel['series'] if s['visual_role'] == 'context_greyscale'))
        extra['series_name'] = 'Not decided'
        panel['series'].append(extra)

        def said(colour, key):
            extra['color_hex'] = colour
            return [m for m in validate_spec.validate_slide_spec_dict(spec, 't')[key] if m.startswith(slide['slide_id']) and any(t in m for t in ('G4.5', 'G4.6'))]
        self.assertEqual(said(validate_spec.SECOND_GREY[mode], 'errors'), [])
        self.assertFalse([m for m in said(validate_spec.SECOND_GREY[mode], 'warnings') if 'share' in m or 'PRIN-DSN-007' in m])
        self.assertTrue(any('a stacked bar may add one lighter grey' in m for m in said('#E5E5E5', 'errors')))
        self.assertTrue(any('share' in m and 'Not decided' in m for m in said(grey, 'warnings')))
        self.assertEqual(validate_spec.load_colour_kits()['neutrals']['context_grey_second'], validate_spec.SECOND_GREY)
        floors = {'live': ('#8C8C8C', 2.0), 'standalone': ('#9E9E9E', 1.6)}
        for m, (base, floor) in floors.items():
            stack = {'chart_family': 'stacked_bar_chart', 'series': [{'visual_role': 'context_greyscale', 'color_hex': validate_spec.SECOND_GREY[m]}]}
            self.assertEqual(validate_spec.stack_second_grey(stack, base, '#FFFFFF', floor), validate_spec.SECOND_GREY[m])
            self.assertIsNone(validate_spec.stack_second_grey({**stack, 'chart_family': 'vertical_bar_chart'}, base, '#FFFFFF', floor))

    def test_sections_left_out_are_counted(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(source_trace.cmd_trace(self.work), 0)
        self.assertIn('2 of 15 source statements were left out by 1 section-wide reason(s)', out.getvalue())
        text = (self.work / 'artifacts/source_trace.md').read_text(encoding='utf-8')
        self.assertIn('5 left out with a reason (3 one by one, 2 in 1 whole section(s)), 0 open', text)
        self.assertIn('### Sections left out as a whole', text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(deckctl.cmd_stamp(self.work / 'artifacts/context_brief.md', 'G1', 'Test'), 0)
        self.assertIn('[NOTE] 2 of 15 source statements', out.getvalue())

    def test_vietnamese_comparisons_without_the_usual_words(self):
        for text in ('Tỷ lệ khách bỏ hàng thấp dần, còn tỷ lệ khách quay lại cao dần.', 'Tỷ lệ này ở nhóm khách quen là 61%.',
                     'Ở câu hỏi thứ nhất, 5% khách chọn giao tận nơi; ở câu hỏi thứ hai, tỷ lệ lựa chọn là 31%.', 'Cửa hàng càng nhỏ, thời gian chờ càng dài.',
                     'Tỷ lệ là 44% ở nội thành và 19% ở ngoại thành.', 'Số khách ở nội thành gấp đôi ngoại thành.', 'Đứng thứ hai là phí giao hàng (27%).',
                     'Tỷ lệ ở đây cao hơn hai phần ba mức chung.'):
            self.assertTrue(source_trace.compares(text), text)
        for text in ('Hơn hai phần ba số khách phải chờ lâu.', 'Trong đó, hơn một nửa đã trả lời phiếu hỏi.', 'Phiếu hỏi được gửi dần trong tháng 9.', 'Cần xử lý gấp đơn hàng quá hạn.',
                     'Có 44% khách trong thành phố trả lời phiếu hỏi.'):
            self.assertFalse(source_trace.compares(text), text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
