# Invoice Change Impact Preview

## 1. Project Overview

Invoice Change Impact Preview is a custom module developed for **Odoo 19 Community Edition**.

The module helps the accounts team understand the potential financial impact before modifying a Draft Vendor Bill. It provides a consolidated preview of the proposed bill amount, amount difference, linked Purchase Orders, PO amount variance, and tax mismatch warnings.

## 2. Problem Statement

When a Vendor Bill differs from its associated Purchase Order, the accounts team needs to review the financial differences before making changes.

Without a consolidated preview, users may need to manually inspect multiple records and calculate the financial impact.

## 3. Proposed Solution

This module introduces an Invoice Change Impact Preview feature for Draft Vendor Bills.

Users can enter a proposed bill total, review the calculated impact, and apply the change after verification. The module proportionally adjusts eligible invoice-line prices, while Odoo recalculates the applicable taxes and updated bill total.

## 4. Key Features

- Proposed bill amount entry
- Current amount and difference calculation
- Linked Purchase Order information
- Purchase Order amount variance analysis
- Purchase Order and Vendor Bill tax mismatch warning
- Proportional invoice-line price adjustment
- Odoo tax recalculation
- Draft Vendor Bill update

## 5. Technology Stack

- Odoo 19 Community Edition
- Python
- XML
- PostgreSQL
- Odoo ORM

## 6. Project Structure

- `models/` – Vendor Bill model extensions
- `wizard/` – Invoice impact preview and calculation logic
- `views/` – Odoo user interface definitions
- `security/` – Access control configuration

## 7. Testing Status

The module has been tested using sample Purchase Orders and Draft Vendor Bills. Amount difference calculations, proportional invoice-line price updates, tax recalculation, and PO variance and tax mismatch checks were tested.

Payment-linked scenario verification is pending.

## 8. Scope and Limitations

- The module does not contact vendors or request clarifications.
- It does not verify supporting documents or determine whether a price revision is justified.
- It does not modify Purchase Orders.
- It does not approve, post, or pay Vendor Bills.
- It does not perform payment reconciliation.
- It does not integrate with Tally or IXI One.
- It does not use AI, ML, or OCR.

## 9. Author

**Swetha S V**

GitHub: https://github.com/SwethaVenkat31
