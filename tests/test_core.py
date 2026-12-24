"""山海算子行为测试。"""

import unittest
from shanhai.core import ShanhaiLedger, ShanhaiError


class TestShanhai(unittest.TestCase):
    def setUp(self):
        self.book = ShanhaiLedger()

    def test_append_only_grows(self):
        first = self.book.append({"山": "昆仑", "向": "西"})
        second = self.book.append({"山": "华山", "向": "东"})
        self.assertEqual(first["seq"], 0)
        self.assertEqual(second["seq"], 1)
        self.assertEqual(second["prev"], first["hash"])

    def test_verify_ok(self):
        self.book.append({"a": 1})
        self.book.append({"b": 2})
        self.assertTrue(self.book.verify())

    def test_tamper_detected(self):
        self.book.append({"a": 1})
        self.book.append({"b": 2})
        self.book.entries[0]["record"]["a"] = 999
        self.assertFalse(self.book.verify())

    def test_empty_record_rejected(self):
        with self.assertRaises(ShanhaiError):
            self.book.append({})
        with self.assertRaises(ShanhaiError):
            self.book.append("不是字典")

    def test_entry_out_of_range(self):
        with self.assertRaises(ShanhaiError):
            self.book.entry(0)


if __name__ == "__main__":
    unittest.main()
