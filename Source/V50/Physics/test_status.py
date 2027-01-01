"""Regression tests simulate source changes without touching any asset."""
from pathlib import Path
from functools import cache
import sys
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import status

ROOT = status.ROOT
baseline_digest = cache(status.digest)


class ChangeTests(unittest.TestCase):
    def changed(self, key):
        original = baseline_digest
        def simulate(path):
            if path == ROOT / key:
                return 'simulated mismatch'
            return original(path)
        with patch.object(status, 'digest', simulate):
            return status.audit(ROOT)['stale']

    def test_initial(self):
        report = status.audit(ROOT)
        self.assertTrue(report['current'])
        self.assertEqual((report['tracks'], report['frames']), (21, 2611))

    def test_motion_only(self):
        self.assertEqual(self.changed('Motion/Clips/wrist.bin'), ['wrist'])

    def test_output_only(self):
        self.assertEqual(self.changed('Cache/SolverOutput/seat-collision.gz'), ['seat'])

    def test_legacy_only(self):
        self.assertEqual(self.changed('Cache/Web/turn-contact.gz'), ['legacy'])

    def test_scene_only(self):
        original = status.read_object
        def simulate(path):
            data = original(path)
            if path == ROOT / 'Physics/props.json':
                data['seat'] = .425
            return data
        with patch.object(status, 'read_object', simulate):
            self.assertEqual(status.audit(ROOT)['stale'], ['seat'])

    def test_shared(self):
        for asset in ['Rig/rig156.json', 'Model/Web/character-static.glb.gz',
                      'Physics/Anatomy/rings.npz', 'Physics/engine/drive.py']:
            self.assertEqual(len(self.changed(asset)), 21, asset)

    def test_no_texture_dependency(self):
        self.assertEqual(self.changed('Model/Web/FaceNeutral.png'), [])


if __name__ == '__main__':
    unittest.main()
