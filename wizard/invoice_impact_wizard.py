
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class InvoiceImpactPreviewWizard(models.TransientModel):
    _name = "invoice.impact.preview.wizard"
    _description = "Invoice Change Impact Preview"

    move_id = fields.Many2one(
        "account.move", string="Vendor Bill", required=True, readonly=True
    )
    currency_id = fields.Many2one(
        "res.currency", related="move_id.currency_id", readonly=True
    )
    current_total = fields.Monetary(
        string="Current Bill Amount",
        related="move_id.amount_total",
        currency_field="currency_id",
        readonly=True,
    )
    proposed_total = fields.Monetary(
        string="Proposed Amount",
        currency_field="currency_id",
        required=True,
    )
    difference = fields.Monetary(
        string="Difference",
        compute="_compute_difference",
        currency_field="currency_id",
    )
    purchase_order_ids = fields.Many2many(
        "purchase.order",
        string="Linked Purchase Orders",
        compute="_compute_links",
    )
    payment_ids = fields.Many2many(
        "account.payment",
        string="Linked Payments",
        compute="_compute_links",
    )
    impact_summary = fields.Text(
        string="Impact Summary", compute="_compute_links"
    )

    @api.depends("current_total", "proposed_total")
    def _compute_difference(self):
        for wizard in self:
            wizard.difference = wizard.proposed_total - wizard.current_total

    @api.depends(
        "move_id",
        "move_id.invoice_line_ids.purchase_line_id",
        "move_id.invoice_line_ids.tax_ids",
        "move_id.invoice_line_ids.price_subtotal",
        "move_id.payment_ids",
        "move_id.payment_state",
        "move_id.amount_untaxed",
        "move_id.amount_total",
        "proposed_total",
    )
    def _compute_links(self):
        for wizard in self:
            if not wizard.move_id:
                wizard.purchase_order_ids = False
                wizard.payment_ids = False
                wizard.impact_summary = ""
                continue

            move = wizard.move_id
            orders = move.invoice_line_ids.mapped(
                "purchase_line_id.order_id"
            )
            payments = (
               move.payment_ids
               | move.matched_payment_ids
               | move.reconciled_payment_ids
            )

            wizard.purchase_order_ids = orders
            wizard.payment_ids = payments

            order_text = ", ".join(orders.mapped("name")) or "None"
            payment_text = ", ".join(payments.mapped("display_name")) or "None"

            difference = wizard.proposed_total - move.amount_total
            change_type = (
                "Increase" if difference > 0
                else "Decrease" if difference < 0
                else "No change"
            )

            summary = [
                f"Vendor Bill: {move.ref or move.name or 'Draft Bill'}",
                f"Vendor: {move.partner_id.name}",
                f"Bill Status: {move.state.title()}",
                f"Payment Status: {move.payment_state.title()}",
                f"Current Bill Total: {move.currency_id.symbol} "
                f"{move.amount_total:,.2f}",
                f"Proposed Bill Total: {move.currency_id.symbol} "
                f"{wizard.proposed_total:,.2f}",
                f"{change_type}: {move.currency_id.symbol} "
                f"{abs(difference):,.2f}",
                f"Linked Purchase Orders: {order_text}",
                f"Linked Payments: {payment_text}",
            ]

            if orders:
                po_currencies = orders.mapped("currency_id")

                if len(po_currencies) == 1 and (
                    po_currencies == move.currency_id
                ):
                    po_untaxed = sum(orders.mapped("amount_untaxed"))

                    proposed_untaxed = (
                        move.amount_untaxed * wizard.proposed_total
                        / move.amount_total
                        if move.amount_total
                        else 0.0
                    )

                    po_difference = proposed_untaxed - po_untaxed

                    summary.extend([
                        "",
                        "PURCHASE ORDER IMPACT",
                        f"PO Untaxed Amount: {move.currency_id.symbol} "
                        f"{po_untaxed:,.2f}",
                        f"Estimated Proposed Bill Untaxed Amount: "
                        f"{move.currency_id.symbol} {proposed_untaxed:,.2f}",
                        f"Untaxed Difference: {move.currency_id.symbol} "
                        f"{po_difference:,.2f}",
                    ])

                    if abs(po_difference) > move.currency_id.rounding:
                        summary.append(
                            "WARNING: Proposed bill untaxed amount "
                            "does not match the linked PO amount."
                        )
                    else:
                        summary.append(
                            "PO amount check: No untaxed amount mismatch."
                        )
                else:
                    summary.append(
                        "PO amount comparison skipped: linked PO currencies "
                        "are different from the bill currency or each other."
                    )

                po_taxes = orders.mapped("order_line.tax_ids")
                bill_taxes = move.invoice_line_ids.mapped("tax_ids")

                po_tax_names = sorted(set(po_taxes.mapped("name")))
                bill_tax_names = sorted(set(bill_taxes.mapped("name")))

                summary.extend([
                    "",
                    "TAX COMPARISON",
                    f"PO Taxes: {', '.join(po_tax_names) or 'None'}",
                    f"Bill Taxes: {', '.join(bill_tax_names) or 'None'}",
                ])

                if po_tax_names != bill_tax_names:
                    summary.append(
                        "WARNING: Purchase Order taxes and Vendor Bill "
                        "taxes do not match."
                    )
                else:
                    summary.append("Tax check: Tax names match.")

            summary.append(
                "Preview only. Purchase Orders and accounting records "
                "are not changed by this preview."
            )

            wizard.impact_summary = "\n".join(summary)

    def action_apply_change(self):
        self.ensure_one()

        move = self.move_id

        if move.move_type != "in_invoice":
            raise UserError(_("This action is only for vendor bills."))

        if move.state != "draft":
            raise UserError(_("Only Draft vendor bills can be changed."))

        if self.proposed_total <= 0:
            raise UserError(_("The proposed amount must be greater than zero."))

        if move.amount_total <= 0:
            raise UserError(_("The current bill amount must be greater than zero."))

        lines = move.invoice_line_ids.filtered(
            lambda line: line.display_type == "product"
        )

        if not lines:
            raise UserError(_("No invoice lines are available to update."))

        factor = self.proposed_total / move.amount_total

        for line in lines:
            line.write({
                "price_unit": line.price_unit * factor,
            })

        move.invalidate_recordset(["amount_total"])

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Bill Updated"),
                "message": _(
                    "Invoice lines were updated. New bill total: %s"
                ) % move.currency_id.format(move.amount_total),
                "type": "success",
                "sticky": True,
                "next": {"type": "ir.actions.act_window_close"},
            },
        }
