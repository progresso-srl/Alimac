# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
from odoo import fields, models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    alimac_operator_id = fields.Many2one(
        "alimac.mrp.operator",
        string="Effettuata da",
        index="btree_not_null",
        tracking=True,
        ondelete="restrict",
    )
