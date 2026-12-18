
from odoo import _, api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    bill_display_number = fields.Char(
        string="Bill Number",
        compute="_compute_bill_display_number",
    )

    @api.depends("ref", "name")
    def _compute_bill_display_number(self):
        for move in self:
            move.bill_display_number = move.ref or move.name or "/"

    def action_preview_change_impact(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Preview Change Impact"),
            "res_model": "invoice.impact.preview.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_move_id": self.id,
                "default_proposed_total": self.amount_total,
            },
        }
