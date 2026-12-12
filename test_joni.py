import sqlite3
import tempfile
import unittest
from pathlib import Path
from joni import Ledger, State


class Experiment(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'test.db'
        self.db = Ledger(self.path)
        self.addCleanup(lambda: self.db.close())
        self.db.method('A')
        self.db.method('B', 'A')
        self.db.method('C', 'B')
        self.db.observe('one', 'A', 't1', 'd1', 'pass')

    def test_return_and_naive_control(self):
        for i, method in enumerate('BCA'):
            self.db.forward(str(i), method, 'one' if i == 0 else str(i-1))
        s = self.db.state('A')
        self.assertEqual(s, State(4, 1, 1, 0, 'open'))
        self.assertTrue(s.reports >= 2)  # naive threshold gives false acceptance

    def test_repeated_data(self):
        self.db.observe('two', 'B', 't2', 'd1', 'pass')
        self.assertEqual(self.db.state('C'), State(2, 2, 1, 0, 'open'))

    def test_missing_source(self):
        self.db.observe('two', 'C', 't2', 'd2', 'pass')
        self.db.observe('three', 'B', 't3', ' ', 'pass')
        self.assertEqual(self.db.state('A'), State(3, 3, 2, 1, 'open'))

    def test_restart_and_counterexample(self):
        self.db.observe('two', 'C', 't2', 'd2', 'pass')
        self.assertEqual(self.db.state('A').verdict, 'candidate')
        self.db.observe('three', 'B', 't3', 'd3', 'fail')
        self.db.close()
        self.db = Ledger(self.path)
        for method in 'ABC':
            self.assertEqual(self.db.state(method).verdict, 'review')

    def test_isolation(self):
        self.db.method('D')
        self.assertEqual(self.db.state('D'), State(0, 0, 0, 0, 'open'))
        with self.assertRaises(KeyError):
            self.db.state('absent')

    def test_integrity(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.method('D', 'unknown')
        with self.assertRaises(KeyError):
            self.db.forward('x', 'C', 'missing')
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.observe('two', 'C', 't1', 'd2', 'fail')
        self.assertEqual(self.db.state('A').trials, 1)
