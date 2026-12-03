# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
"""Aggiornamento 1.1.0: Effettuata da passa dal campo Studio all'elenco operatori."""
from odoo import SUPERUSER_ID, api

from odoo.addons.alimac_base.hooks import _deactivate_studio, _migrate_operator


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    _migrate_operator(env)
    _deactivate_studio(env)
