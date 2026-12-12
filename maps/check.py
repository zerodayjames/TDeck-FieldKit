import unittest
from pathlib import Path
import tempfile
import subprocess
import sys


class MapTest(unittest.TestCase):
    def test_plan(self):
        with tempfile.TemporaryDirectory() as folder:
            tool = Path(__file__).with_name('usgs.py').resolve()
            self.assertTrue(tool.is_file(), 'missing USGS planner')
            cmd = [sys.executable, str(tool), '38.89', '-77.035', '12', '13']
            self.assertIn('18 tiles', subprocess.check_output(cmd, cwd=folder, text=True))
            self.assertFalse(list(Path(folder).iterdir()))
            self.assertNotEqual(subprocess.run(cmd[:-1]+['20'], cwd=folder, capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
