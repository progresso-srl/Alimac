# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
from odoo import fields, models


class AlimacMrpOperator(models.Model):
    """Elenco dei nomi per "Effettuata da" sugli ordini di produzione.

    È un elenco gestito da Alimac, non legato a utenti o dipendenti.
    """

    _name = "alimac.mrp.operator"
    _description = "Operatore di produzione"
    _order = "sequence, name"

    name = fields.Char(string="Nome", required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _name_uniq = models.Constraint("unique (name)", "Esiste già un operatore con questo nome.")
