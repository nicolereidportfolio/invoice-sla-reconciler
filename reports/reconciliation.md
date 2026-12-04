# Invoice and SLA reconciliation

Reviewed 7 invoices totaling $29,516.00. **Found $2,661.00 to recover** across 3 vendors.

| Vendor | Findings | To recover |
|---|---|---|
| Contoso Licensing | 2 | $261.00 |
| Fabrikam Backup | 1 | $1,782.00 |
| Northwind Telecom | 3 | $618.00 |

## Findings

| Vendor | Invoice | Period | Check | Item | Detail | Amount |
|---|---|---|---|---|---|---|
| Contoso Licensing | CL-2026-11 | 2026-11 | Billed above usage | M365-E3 | Billed for 212; inventory shows 205 in use. | $252.00 |
| Contoso Licensing | CL-2026-11 | 2026-11 | Math error | M365-F3 | 64 x $8.00 = $512.00, billed $521.00. | $9.00 |
| Fabrikam Backup | FB-7781B | 2026-10 | Duplicate invoice |  | 2026-10 was already billed on FB-7781. | $1,782.00 |
| Northwind Telecom | NW-10592 | 2026-11 | SLA credit not applied | SLA-CREDIT | Uptime was 99.31%, which earns a 10% credit ($408.00). Credit on invoice: $0.00. | $408.00 |
| Northwind Telecom | NW-10592 | 2026-11 | Price above contract | SIP-LINE | Billed $19.50 per unit; contract rate is $18.00. | $210.00 |
| Northwind Telecom | NW-10592 | 2026-11 | Not in contract | ROUTER-RENT | Router rental isn't a contracted item. Confirm it was approved. | $0.00 |

## Dispute summaries

Ready to paste into an email to each vendor.

### Contoso Licensing

> **To Contoso Licensing billing:** We reviewed the invoices below against our agreement and found 2 items to correct, totaling **$261.00**. Please issue a credit or revised invoice and confirm by reply.
>
> - Invoice CL-2026-11, 2026-11. Billed above usage (M365-E3): Billed for 212; inventory shows 205 in use. Amount: $252.00.
> - Invoice CL-2026-11, 2026-11. Math error (M365-F3): 64 x $8.00 = $512.00, billed $521.00. Amount: $9.00.

### Fabrikam Backup

> **To Fabrikam Backup billing:** We reviewed the invoices below against our agreement and found 1 item to correct, totaling **$1,782.00**. Please issue a credit or revised invoice and confirm by reply.
>
> - Invoice FB-7781B, 2026-10. Duplicate invoice: 2026-10 was already billed on FB-7781. Amount: $1,782.00.

### Northwind Telecom

> **To Northwind Telecom billing:** We reviewed the invoices below against our agreement and found 3 items to correct, totaling **$618.00**. Please issue a credit or revised invoice and confirm by reply.
>
> - Invoice NW-10592, 2026-11. SLA credit not applied: Uptime was 99.31%, which earns a 10% credit ($408.00). Credit on invoice: $0.00. Amount: $408.00.
> - Invoice NW-10592, 2026-11. Price above contract (SIP-LINE): Billed $19.50 per unit; contract rate is $18.00. Amount: $210.00.
> - Invoice NW-10592, 2026-11. Not in contract (ROUTER-RENT): Router rental isn't a contracted item. Confirm it was approved.
