import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from reconcile import credit_percent, reconcile  # noqa: E402


def inv(number, item, qty, price, total=None, period="2026-11", vendor="V"):
    total = qty * price if total is None else total
    return {"vendor": vendor, "invoice_number": number, "period": period, "item_code": item,
            "description": item, "quantity": str(qty), "unit_price": str(price), "line_total": str(total)}


def dataset(invoices, usage=(), uptime=None):
    return {
        "invoices": list(invoices),
        "contract_rates": [{"vendor": "V", "item_code": "LIC", "unit_rate": "10"}],
        "usage": list(usage),
        "sla_terms": [{"vendor": "V", "below_pct": "99.9", "credit_pct": "5"},
                      {"vendor": "V", "below_pct": "99.0", "credit_pct": "20"}],
        "sla_results": [] if uptime is None else [{"vendor": "V", "period": "2026-11", "uptime_pct": str(uptime)}],
    }


def found(data):
    return {(f.check, round(f.amount, 2)) for f in reconcile(data)}


class ReconcileTests(unittest.TestCase):
    def test_clean_invoice(self):
        self.assertEqual(reconcile(dataset([inv("A", "LIC", 10, 10)])), [])

    def test_price_above_contract(self):
        self.assertIn(("Price above contract", 20.0), found(dataset([inv("A", "LIC", 10, 12)])))

    def test_billed_above_usage(self):
        usage = [{"vendor": "V", "period": "2026-11", "item_code": "LIC", "quantity": "8"}]
        self.assertIn(("Billed above usage", 20.0), found(dataset([inv("A", "LIC", 10, 10)], usage)))

    def test_math_error(self):
        self.assertIn(("Math error", 5.0), found(dataset([inv("A", "LIC", 10, 10, total=105)])))

    def test_not_in_contract(self):
        self.assertIn(("Not in contract", 0.0), found(dataset([inv("A", "EXTRA", 1, 50)])))

    def test_duplicate_invoice_for_same_period(self):
        result = found(dataset([inv("A", "LIC", 10, 10), inv("B", "LIC", 10, 10)]))
        self.assertIn(("Duplicate invoice", 100.0), result)

    def test_sla_credit_owed_when_missing(self):
        self.assertIn(("SLA credit not applied", 5.0), found(dataset([inv("A", "LIC", 10, 10)], uptime=99.5)))

    def test_sla_credit_already_applied(self):
        data = dataset([inv("A", "LIC", 10, 10), inv("A", "SLA-CREDIT", 1, -5)], uptime=99.5)
        self.assertEqual(reconcile(data), [])

    def test_worst_tier_wins(self):
        tiers = [{"below_pct": "99.9", "credit_pct": "5"}, {"below_pct": "99.0", "credit_pct": "20"}]
        self.assertEqual(credit_percent(tiers, 98.7), 20)
        self.assertEqual(credit_percent(tiers, 99.95), 0)


if __name__ == "__main__":
    unittest.main()
