import unittest
import tempfile
from pathlib import Path
from fractions import Fraction
import check

class Checks(unittest.TestCase):
    def test_finite_checks(self):
        check.checks()
    def test_empty_window(self):
        with self.assertRaises(ValueError): check.plv_squared([],[])
    def test_mismatched_window(self):
        with self.assertRaises(ValueError): check.plv_squared([0],[0,1])
    def test_nontrivial_squared_plv(self):
        self.assertEqual(check.plv_squared([0,0],[0,1]), Fraction(1,2))
    def test_source_rejects_modified_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.pdf'; p.write_bytes(b'not the original')
            with self.assertRaises(ValueError): check.source_check(p)
