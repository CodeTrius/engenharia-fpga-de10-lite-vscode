import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import build_and_program as fpga


class CableTests(unittest.TestCase):
    def run_flow(self, listing):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'output_files').mkdir()
            (root / 'output_files' / 'top.sof').touch()
            with patch.object(fpga, 'PASTA', root), patch.object(fpga.shutil, 'which', return_value='quartus'), patch.object(fpga, 'executar') as execute, patch.object(fpga.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, stdout=listing)):
                try:
                    fpga.main()
                except RuntimeError:
                    pass
                return [call.args[0] for call in execute.call_args_list if call.args[0][0] == 'quartus_pgm']

    def test_selects_detected_index(self):
        commands = self.run_flow('1) Other cable\n3) USB-Blaster [USB-0]\n')
        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0][2], '3')

    def test_does_not_program_without_unique_cable(self):
        for listing in ('1) Other cable\n', '1) USB-Blaster\n2) USB-Blaster II\n'):
            with self.subTest(listing=listing):
                self.assertEqual(self.run_flow(listing), [])


if __name__ == '__main__':
    unittest.main()
