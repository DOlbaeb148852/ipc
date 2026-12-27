import unittest

from calc import calc


class CalcTest(unittest.TestCase):
    def test_values(self):
        for text, value in (("12+30*2", 72), ("(1+2)*3", 9), ("-4/8", -0.5), ("10-2-3", 5)):
            self.assertEqual(calc(text), value, text)

    def test_errors(self):
        for text in ("", "1/0", "2+", "(1", "1 2", "__import__('os')", "1" * 500):
            with self.assertRaises(ValueError, msg=text):
                calc(text)


if __name__ == "__main__":
    unittest.main()
