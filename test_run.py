import os
from pathlib import Path
from unittest import TestCase, mock
from tempfile import TemporaryDirectory
import run
import sys
sys.path.insert(0,str(run.S))
import live_report as live

class TestPipeline(TestCase):
    def test_unsupported(self):
        with self.assertRaises(RuntimeError):
            run.check_target('acetaminophen')

    def test_missing_data_and_bad_output(self):
        with TemporaryDirectory() as tmp:
            old=Path.cwd()
            try:
                os.chdir(tmp)
                Path('results').mkdir()
                with self.assertRaises(FileNotFoundError):
                    run.validate_route()
                Path('results/evidence.txt').write_text('test')
                with mock.patch.object(live,'request',return_value=('1|invalid',[])) as call:
                    with self.assertRaises(ValueError):
                        live.compose(run.ROOT)
                    self.assertEqual(call.call_count,5)
                self.assertFalse(Path('verified.json').exists())
                self.assertFalse(Path('report/report.docx').exists())
            finally:
                os.chdir(old)

    def test_skill_matches(self):
        self.assertEqual((run.ROOT/'.agents/skills/synthesis-report/SKILL.md').read_bytes(),
                         (run.ROOT/'skill/synthesis-report/SKILL.md').read_bytes())
