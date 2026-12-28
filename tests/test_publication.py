"""Publication failure preservation and audited expanded cohort contracts."""
from datetime import date
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from scripts import pipeline as p
from scripts import publication
from scripts import title_audit
from scripts import analysis


class PublicationTests(unittest.TestCase):
    def test_failed_acquisition_preserves_both_active_pointers_and_records_attempt(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ['data/current.json', 'analysis/current.json', 'dist/title-audit.json', 'dist/publication.json']:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p.ROOT / name, path)
            original = {name: (root / name).read_bytes() for name in ['data/current.json', 'analysis/current.json']}
            with patch.object(publication.c, 'create', side_effect=p.PipelineError('upstream unavailable')):
                with self.assertRaisesRegex(p.PipelineError, 'unavailable'):
                    publication.refresh(root, date(2026, 11, 11))
            for name, content in original.items():
                self.assertEqual((root / name).read_bytes(), content)
            latest = p.read_json(root / 'dist/publication.json')['history'][0]
            self.assertEqual(latest['status'], 'failed_retained_last_good')
            self.assertIn('upstream unavailable', latest['message'])

    def seeded_root(self, temporary, published):
        root = Path(temporary)
        for name in ['data/current.json', 'analysis/current.json', 'dist/title-audit.json', 'dist/publication.json']:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p.ROOT / name, path)
        pointer = p.read_json(root / 'data/current.json')
        p.atomic_write(root / 'data/current.json', p.encoded({**pointer, 'as_of': published}))
        return root

    def test_late_run_uses_the_last_complete_day(self):
        asked = []

        def create(root, candidate, as_of):
            asked.append(as_of)
            if as_of == date(2026, 12, 10):
                raise p.NotYetPublished('Incomplete gta-vi: 1 missing day(s), first 2026-12-09', 1)
            for folder in ('data', 'analysis', 'dist/data', 'dist/analysis', 'docs'):
                (candidate / folder).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p.ROOT / 'dist/title-audit.json', candidate / 'dist/title-audit.json')
            (candidate / 'docs/FINDINGS.md').write_text('candidate findings')

        with tempfile.TemporaryDirectory() as temporary:
            root = self.seeded_root(temporary, '2026-11-16')
            (root / 'docs').mkdir()
            with patch.object(publication.c, 'create', side_effect=create):
                publication.refresh(root, date(2026, 12, 10))
            latest = p.read_json(root / 'dist/publication.json')['history'][0]
            self.assertEqual(asked, [date(2026, 12, 10), date(2026, 12, 9)])
            self.assertEqual(latest['status'], 'validated')
            self.assertIn('used the last complete day, 2026-12-08', latest['message'])
            self.assertEqual((root / 'docs/FINDINGS.md').read_text(), 'candidate findings')

    def test_late_run_with_nothing_newer_is_not_a_failure_and_never_goes_backwards(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = self.seeded_root(temporary, '2026-12-09')
            before = (root / 'data/current.json').read_bytes()
            with patch.object(publication.c, 'create', side_effect=p.NotYetPublished('not ready', 1)) as create:
                publication.refresh(root, date(2026, 12, 10))
            self.assertEqual(create.call_count, 1)
            self.assertEqual((root / 'data/current.json').read_bytes(), before)
            latest = p.read_json(root / 'dist/publication.json')['history'][0]
            self.assertEqual(latest['status'], 'validated')
            self.assertIn('No newer complete day', latest['message'])

    def test_long_source_outage_still_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = self.seeded_root(temporary, '2026-11-16')
            with patch.object(publication.c, 'create', side_effect=p.NotYetPublished('not ready', 1)) as create:
                with self.assertRaises(p.NotYetPublished):
                    publication.refresh(root, date(2026, 12, 10))
            self.assertEqual(create.call_count, publication.MAX_SOURCE_LAG_DAYS + 1)
            latest = p.read_json(root / 'dist/publication.json')['history'][0]
            self.assertEqual(latest['status'], 'failed_retained_last_good')

    def test_live_audit_covers_the_exact_cohort_and_preserves_known_warnings(self):
        audit = title_audit.verify(p.ROOT)
        self.assertEqual(len(audit['series']), 20)
        spider = next(s for s in audit['series'] if s['series_id'] == 'spider-man')
        self.assertIn('configured_title_is_redirect', spider['flags'])
        self.assertNotEqual(spider['canonical_article'], spider['configured_article'])

    def test_groups_partition_identical_target_predictions(self):
        pointer = p.read_json(p.ROOT / 'analysis/current.json')
        result = p.read_json(p.ROOT / 'analysis' / pointer['files']['analysis.json'])
        groups = result['benchmark']['release_groups']
        self.assertEqual(groups['original_launch']['scored_days'], 810)
        self.assertEqual(groups['console_rerelease']['scored_days'], 45)
        self.assertEqual(sum(g['scored_days'] for g in groups.values()), result['benchmark']['pooled']['scored_days'])
        self.assertEqual(len(result['events']), 26)


if __name__ == '__main__':
    unittest.main()
