---
name: sap-actual-costing
group: erp-sap-enterprise-systems
description: "Analyze SAP actual costing with the Material Ledger: periodic unit price, multilevel price determination, revaluation and closing entries. Use for period-end actual cost questions."
keywords_th: ["ต้นทุนจริง SAP", "Material Ledger", "ราคาเฉลี่ยตามงวด", "ปิดงวดต้นทุน", "CKMLCP", "ต้นทุนจริงหลายระดับ", "ตรวจสอบ ML"]
keywords_en: ["actual costing", "material ledger", "periodic unit price", "CKMLCP", "CKM3N", "multilevel price determination", "ML closing"]
related: ["sap-standard-costing", "sap-product-costing", "sap-gl-reconciliation", "inventory-model"]
---
# sap-actual-costing

## When to use
- Explain why a material's periodic unit price differs from its standard or moving price.
- Diagnose a failed or incomplete actual costing run in a period.
- Trace how price and quantity variances flow into the next level of the structure.

## When NOT to use
- Planning-stage cost estimates: use `sap-product-costing`.
- Variance categories on production orders alone: use `sap-standard-costing`.

## Procedure
1. Confirm release (ECC or S/4HANA), company code, plant, period, currencies/valuation types, and whether Material Ledger actual costing is active for the plant.
2. Check price determination control and price control on the material (MBEW fields MLAST and VPRSV); confirm the permitted values in the system.
3. Read the Material Ledger period data (CKMLHD, CKMLPP, CKMLCR); confirm the table set for the release.
4. Check the costing run step sequence in CKMLCP (selection, single-level, multilevel, revaluation, closing entries, posting) and list the status of each step per material.
5. Periodic unit price = (opening value + receipts value + price and exchange differences) / (opening quantity + receipts quantity); recompute for a sample.
6. Verify the closing entries reconcile to the inventory and price-difference accounts.
7. Compare with CKM3N for the sampled materials, including the process view.
8. Document materials with errors, open periods and cross-period dependencies.

## Output
A per-material table (opening, receipts, variances, periodic price, ending value), step status log, error list, and posting reconciliation.

## Verify
- Recomputed periodic price equals CKM3N for the sample.
- Ending value equals ending quantity x periodic price within rounding.
- Revaluation postings net to the amounts on the price-difference accounts.
