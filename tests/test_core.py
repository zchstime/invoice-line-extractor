import unittest
from invoice_line_extractor.__main__ import extract
class Tests(unittest.TestCase):
 def test_math_and_discrepancy(self):
  result=extract("Widget | 2 | $12.50\nService | 1 | 20.00\nTotal: 46.00"); self.assertEqual(result["calculated"],45); self.assertEqual(result["difference"],1)
if __name__=="__main__": unittest.main()
