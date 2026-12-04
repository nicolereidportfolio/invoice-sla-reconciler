"""Reconcile vendor invoices against contract rates, actual usage and SLA credits.

Finds money owed back: prices above the contract rate, quantities above what
was actually used, math errors, items not in the contract, duplicate invoices,
and SLA credits the vendor didn't apply. Writes a report with a ready-to-send
dispute summary for each vendor. Standard library only.

    python reconcile.py --data samples --out reports
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path

CREDIT_CODE = "SLA-CREDIT"
TOLERANCE = 0.01


@dataclass
class Finding:
    vendor: str
    invoice: str
    period: str
    check: str
    item: str
    detail: str
    amount: float          # money owed back to us (positive)


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]


def money(x: float) -> str:
    return f"${x:,.2f}"


def credit_percent(tiers: list[dict], uptime: float) -> float:
    """Return the credit for the worst tier the uptime falls below (tiers are 'below X% -> Y% credit')."""
    owed = 0.0
    for t in tiers:
        if uptime < float(t["below_pct"]):
            owed = max(owed, float(t["credit_pct"]))
    return owed


def reconcile(data: dict[str, list[dict]]) -> list[Finding]:
    rates = {(r["vendor"], r["item_code"]): float(r["unit_rate"]) for r in data["contract_rates"]}
    usage = {(u["vendor"], u["period"], u["item_code"]): float(u["quantity"]) for u in data["usage"]}
    tiers: dict[str, list[dict]] = defaultdict(list)
    for t in data["sla_terms"]:
        tiers[t["vendor"]].append(t)
    uptime = {(s["vendor"], s["period"]): float(s["uptime_pct"]) for s in data["sla_results"]}

    findings: list[Finding] = []
    invoices: dict[str, list[dict]] = defaultdict(list)
    for line in data["invoices"]:
        invoices[line["invoice_number"]].append(line)

    # Duplicate invoices: same vendor and period billed on more than one invoice number
    by_period: dict[tuple, list[str]] = defaultdict(list)
    for number, lines in invoices.items():
        by_period[(lines[0]["vendor"], lines[0]["period"])].append(number)
    duplicates = set()
    for (vendor, period), numbers in by_period.items():
        for extra in sorted(numbers)[1:]:
            total = sum(float(l["line_total"]) for l in invoices[extra])
            findings.append(Finding(vendor, extra, period, "Duplicate invoice", "",
                                    f"{period} was already billed on {sorted(numbers)[0]}.", round(total, 2)))
            duplicates.add(extra)

    for number, lines in invoices.items():
        if number in duplicates:
            continue
        vendor, period = lines[0]["vendor"], lines[0]["period"]
        charges = 0.0
        credited = 0.0
        for l in lines:
            item, qty, price, total = l["item_code"], float(l["quantity"]), float(l["unit_price"]), float(l["line_total"])
            if item == CREDIT_CODE:
                credited += -total
                continue
            charges += total
            if abs(qty * price - total) > TOLERANCE:
                findings.append(Finding(vendor, number, period, "Math error", item,
                                        f"{qty:g} x {money(price)} = {money(qty * price)}, billed {money(total)}.",
                                        round(total - qty * price, 2)))
            contract = rates.get((vendor, item))
            if contract is None:
                findings.append(Finding(vendor, number, period, "Not in contract", item,
                                        f"{l['description']} isn't a contracted item. Confirm it was approved.", 0.0))
                continue
            if price > contract + TOLERANCE:
                findings.append(Finding(vendor, number, period, "Price above contract", item,
                                        f"Billed {money(price)} per unit; contract rate is {money(contract)}.",
                                        round((price - contract) * qty, 2)))
            used = usage.get((vendor, period, item))
            if used is not None and qty > used:
                findings.append(Finding(vendor, number, period, "Billed above usage", item,
                                        f"Billed for {qty:g}; inventory shows {used:g} in use.",
                                        round((qty - used) * min(price, contract), 2)))

        if (vendor, period) in uptime and vendor in tiers:
            pct = credit_percent(tiers[vendor], uptime[(vendor, period)])
            owed = round(charges * pct / 100, 2)
            if owed - credited > TOLERANCE:
                findings.append(Finding(vendor, number, period, "SLA credit not applied", CREDIT_CODE,
                                        f"Uptime was {uptime[(vendor, period)]:.2f}%, which earns a {pct:g}% credit "
                                        f"({money(owed)}). Credit on invoice: {money(credited)}.",
                                        round(owed - credited, 2)))

    return sorted(findings, key=lambda f: (f.vendor, f.period, -f.amount))


def dispute_summary(vendor: str, items: list[Finding]) -> list[str]:
    total = sum(f.amount for f in items)
    noun = "item" if len(items) == 1 else "items"
    lines = [f"> **To {vendor} billing:** We reviewed the invoices below against our agreement and found "
             f"{len(items)} {noun} to correct, totaling **{money(total)}**. Please issue a credit or revised "
             "invoice and confirm by reply.", ">"]
    for f in items:
        item = f" ({f.item})" if f.item and f.item != CREDIT_CODE else ""
        lines.append(f"> - Invoice {f.invoice}, {f.period}. {f.check}{item}: {f.detail}"
                     + (f" Amount: {money(f.amount)}." if f.amount else ""))
    return lines + [""]


def write_report(findings: list[Finding], data: dict[str, list[dict]], out: Path) -> Path:
    billed = sum(float(l["line_total"]) for l in data["invoices"] if l["item_code"] != CREDIT_CODE)
    recoverable = sum(f.amount for f in findings)
    by_vendor: dict[str, list[Finding]] = defaultdict(list)
    for f in findings:
        by_vendor[f.vendor].append(f)
    lines = [
        "# Invoice and SLA reconciliation",
        "",
        f"Reviewed {len({l['invoice_number'] for l in data['invoices']})} invoices totaling {money(billed)}. "
        f"**Found {money(recoverable)} to recover** across {len(by_vendor)} vendors.",
        "",
        "| Vendor | Findings | To recover |",
        "|---|---|---|",
        *[f"| {v} | {len(items)} | {money(sum(f.amount for f in items))} |" for v, items in by_vendor.items()],
        "",
        "## Findings",
        "",
        "| Vendor | Invoice | Period | Check | Item | Detail | Amount |",
        "|---|---|---|---|---|---|---|",
        *[f"| {f.vendor} | {f.invoice} | {f.period} | {f.check} | {f.item} | {f.detail} | {money(f.amount)} |" for f in findings],
        "",
        "## Dispute summaries",
        "",
        "Ready to paste into an email to each vendor.",
        "",
    ]
    for vendor, items in by_vendor.items():
        lines += [f"### {vendor}", ""] + dispute_summary(vendor, items)
    path = out / "reconciliation.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    with (out / "reconciliation.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(Finding.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(asdict(f) for f in findings)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=Path("samples"))
    parser.add_argument("--out", type=Path, default=Path("reports"))
    args = parser.parse_args()
    names = ("invoices", "contract_rates", "usage", "sla_terms", "sla_results")
    data = {n: read_csv(args.data / f"{n}.csv") for n in names}
    findings = reconcile(data)
    args.out.mkdir(parents=True, exist_ok=True)
    path = write_report(findings, data, args.out)
    print(f"{len(findings)} findings, {money(sum(f.amount for f in findings))} to recover. Report: {path}")


if __name__ == "__main__":
    main()
