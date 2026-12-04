"""Write fictional sample vendor data to ../samples.

Three made-up vendors over two months, with a handful of billing problems
planted: a price increase that isn't in the contract, licenses billed after
people left, a math error, a duplicate invoice, an unapproved charge, and an
SLA credit the vendor forgot to apply.
"""

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "samples"


def write(name, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def line(vendor, inv, period, item, desc, qty, price, total=None):
    total = round(qty * price, 2) if total is None else total
    return {"vendor": vendor, "invoice_number": inv, "period": period, "item_code": item, "description": desc,
            "quantity": qty, "unit_price": f"{price:.2f}", "line_total": f"{total:.2f}"}


def main():
    write("contract_rates", [
        {"vendor": "Northwind Telecom", "item_code": "SIP-LINE", "description": "Voice line", "unit": "line/month", "unit_rate": "18.00"},
        {"vendor": "Northwind Telecom", "item_code": "FIBER-1G", "description": "1 Gbps fiber circuit", "unit": "circuit/month", "unit_rate": "650.00"},
        {"vendor": "Contoso Licensing", "item_code": "M365-E3", "description": "Microsoft 365 E3", "unit": "user/month", "unit_rate": "36.00"},
        {"vendor": "Contoso Licensing", "item_code": "M365-F3", "description": "Microsoft 365 F3", "unit": "user/month", "unit_rate": "8.00"},
        {"vendor": "Fabrikam Backup", "item_code": "BACKUP-TB", "description": "Cloud backup storage", "unit": "TB/month", "unit_rate": "45.00"},
        {"vendor": "Fabrikam Backup", "item_code": "ENDPOINT", "description": "Endpoint backup agent", "unit": "device/month", "unit_rate": "4.50"},
    ])
    write("sla_terms", [
        {"vendor": "Northwind Telecom", "metric": "monthly uptime", "below_pct": "99.9", "credit_pct": "5"},
        {"vendor": "Northwind Telecom", "metric": "monthly uptime", "below_pct": "99.5", "credit_pct": "10"},
        {"vendor": "Northwind Telecom", "metric": "monthly uptime", "below_pct": "99.0", "credit_pct": "25"},
        {"vendor": "Fabrikam Backup", "metric": "monthly uptime", "below_pct": "99.9", "credit_pct": "10"},
    ])
    write("sla_results", [
        {"vendor": "Northwind Telecom", "period": "2026-10", "uptime_pct": "99.95"},
        {"vendor": "Northwind Telecom", "period": "2026-11", "uptime_pct": "99.31"},   # earns a 10% credit
        {"vendor": "Fabrikam Backup", "period": "2026-10", "uptime_pct": "99.97"},
        {"vendor": "Fabrikam Backup", "period": "2026-11", "uptime_pct": "99.82"},     # earns 10%, vendor applied it
    ])
    write("usage", [
        {"vendor": "Contoso Licensing", "period": "2026-10", "item_code": "M365-E3", "quantity": "212"},
        {"vendor": "Contoso Licensing", "period": "2026-10", "item_code": "M365-F3", "quantity": "64"},
        {"vendor": "Contoso Licensing", "period": "2026-11", "item_code": "M365-E3", "quantity": "205"},  # 7 people left
        {"vendor": "Contoso Licensing", "period": "2026-11", "item_code": "M365-F3", "quantity": "64"},
        {"vendor": "Northwind Telecom", "period": "2026-10", "item_code": "SIP-LINE", "quantity": "140"},
        {"vendor": "Northwind Telecom", "period": "2026-11", "item_code": "SIP-LINE", "quantity": "140"},
        {"vendor": "Fabrikam Backup", "period": "2026-10", "item_code": "ENDPOINT", "quantity": "276"},
        {"vendor": "Fabrikam Backup", "period": "2026-11", "item_code": "ENDPOINT", "quantity": "270"},
    ])
    nw, cl, fb = "Northwind Telecom", "Contoso Licensing", "Fabrikam Backup"
    invoices = [
        line(nw, "NW-10481", "2026-10", "SIP-LINE", "Voice line", 140, 18.00),
        line(nw, "NW-10481", "2026-10", "FIBER-1G", "1 Gbps fiber circuit", 2, 650.00),
        line(nw, "NW-10592", "2026-11", "SIP-LINE", "Voice line", 140, 19.50),          # price went up
        line(nw, "NW-10592", "2026-11", "FIBER-1G", "1 Gbps fiber circuit", 2, 650.00),
        line(nw, "NW-10592", "2026-11", "ROUTER-RENT", "Router rental", 2, 25.00),      # not in contract
        line(cl, "CL-2026-10", "2026-10", "M365-E3", "Microsoft 365 E3", 212, 36.00),
        line(cl, "CL-2026-10", "2026-10", "M365-F3", "Microsoft 365 F3", 64, 8.00),
        line(cl, "CL-2026-11", "2026-11", "M365-E3", "Microsoft 365 E3", 212, 36.00),   # billed for 212, using 205
        line(cl, "CL-2026-11", "2026-11", "M365-F3", "Microsoft 365 F3", 64, 8.00, total=521.00),  # math error
        line(fb, "FB-7781", "2026-10", "BACKUP-TB", "Cloud backup storage", 12, 45.00),
        line(fb, "FB-7781", "2026-10", "ENDPOINT", "Endpoint backup agent", 276, 4.50),
        line(fb, "FB-7781B", "2026-10", "BACKUP-TB", "Cloud backup storage", 12, 45.00),  # duplicate for October
        line(fb, "FB-7781B", "2026-10", "ENDPOINT", "Endpoint backup agent", 276, 4.50),
        line(fb, "FB-7865", "2026-11", "BACKUP-TB", "Cloud backup storage", 12, 45.00),
        line(fb, "FB-7865", "2026-11", "ENDPOINT", "Endpoint backup agent", 270, 4.50),
    ]
    nov_fb = 12 * 45.00 + 270 * 4.50
    invoices.append(line(fb, "FB-7865", "2026-11", "SLA-CREDIT", "SLA credit, November", 1, -round(nov_fb * 0.10, 2)))
    write("invoices", invoices)
    print(f"Wrote sample data to {OUT}")


if __name__ == "__main__":
    main()
