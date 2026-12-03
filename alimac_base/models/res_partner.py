# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
from odoo import _, api, fields, models
from odoo.tools import SQL

REF_SEQUENCE = "alimac.partner.ref"


class ResPartner(models.Model):
    _inherit = "res.partner"

    # Codice cliente: duplicando un contatto non va copiato
    ref = fields.Char(copy=False)

    alimac_customerinfo_count = fields.Integer(
        string="Listino prodotti",
        compute="_compute_alimac_customerinfo_count",
    )

    def _compute_alimac_customerinfo_count(self):
        groups = self.env["product.customerinfo"]._read_group(
            [("partner_id", "in", self.ids)], ["partner_id"], ["__count"]
        )
        counts = {partner.id: count for partner, count in groups}
        for partner in self:
            partner.alimac_customerinfo_count = counts.get(partner.id, 0)

    def action_alimac_open_customerinfo(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Listino prodotti – %s", self.display_name),
            "res_model": "product.customerinfo",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
            "context": {"default_partner_id": self.id},
        }

    # ------------------------------------------------------------------
    # Codice cliente (Riferimento interno)
    # ------------------------------------------------------------------

    @api.model
    def _alimac_next_ref(self):
        return self.env["ir.sequence"].sudo().next_by_code(REF_SEQUENCE)

    @api.model_create_multi
    def create(self, vals_list):
        # Solo contatti principali (no indirizzi/referenti) e solo se il codice
        # non è già valorizzato, così gli import con il codice non consumano numeri.
        for vals in vals_list:
            if not vals.get("parent_id") and not vals.get("ref"):
                vals["ref"] = self._alimac_next_ref()
        return super().create(vals_list)

    def action_alimac_assign_ref(self):
        """Assegna il codice ai contatti principali selezionati che ne sono privi."""
        for partner in self.filtered(lambda p: not p.parent_id and not p.ref):
            partner.ref = self._alimac_next_ref()

    def _order_field_to_sql(self, alias, field_name, direction, nulls, query):
        # Il Riferimento interno è testo: ordinato così "126" verrebbe dopo "1243".
        # Prima i codici solo numerici in ordine numerico, poi gli altri in ordine alfabetico.
        if field_name == "ref":
            ref = self._field_to_sql(alias, "ref", query)
            return SQL(
                "(CASE WHEN %(ref)s ~ '^[0-9]+$' THEN %(ref)s::bigint END) %(dir)s %(nulls)s, %(ref)s %(dir)s",
                ref=ref,
                dir=direction,
                nulls=nulls,
            )
        return super()._order_field_to_sql(alias, field_name, direction, nulls, query)
