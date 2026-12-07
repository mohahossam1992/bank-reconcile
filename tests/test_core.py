import unittest
from core import reconcile

def row(i, amount='100.00', ref='', day='2026-01-01'):
    return dict(id=i, amount=amount, reference=ref, date=day)

class Tests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(reconcile([row('B','0.30')],[row('L','0.30')])[0]['status'],'matched')
    def test_ambiguity(self):
        result=reconcile([row('B1'),row('B2')],[row('L')])
        self.assertEqual(len(result),3)
        self.assertTrue(all(r['status']=='review' for r in result))
    def test_reference_priority(self):
        result=reconcile([row('B1',ref='A'),row('B2')],[row('L1',ref='A'),row('L2')])
        self.assertEqual({(r['bank_id'],r['ledger_id']) for r in result},{('B1','L1'),('B2','L2')})
    def test_conflict(self):
        self.assertTrue(all(r['status']=='review' for r in reconcile([row('B',ref='A')],[row('L',ref='B')])))
    def test_date_sign(self):
        for r in [row('L','-100'),row('L',day='2026-01-05')]:
            self.assertEqual(len(reconcile([row('B')],[r],3)),2)
        self.assertEqual(reconcile([row('B')],[row('L',day='2026-01-04')],3)[0]['status'],'matched')
    def test_validation(self):
        for r in [row('B','NaN'),row('B','1.001'),row('', '1'),row('B',day='invalid')]:
            with self.assertRaises(ValueError): reconcile([r],[])
        with self.assertRaises(ValueError): reconcile([row('B'),row('B')],[])
    def test_coverage(self):
        bank=[row('B1',ref='A'),row('B2','200'),row('B3','300')]
        ledger=[row('L1',ref='A'),row('L2','200'),row('L3','400')]
        result=reconcile(bank,ledger)
        self.assertCountEqual([r['bank_id'] for r in result if r['bank_id']],[r['id'] for r in bank])
        self.assertCountEqual([r['ledger_id'] for r in result if r['ledger_id']],[r['id'] for r in ledger])
    def test_empty(self): self.assertEqual(reconcile([],[]),[])
