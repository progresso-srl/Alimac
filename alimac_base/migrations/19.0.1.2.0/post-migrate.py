# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
"""Aggiornamento 1.2.0: sequenza del codice cliente (Riferimento interno).

La sequenza parte da 8204. Se nel database ci sono già codici numerici
>= 8204 (es. riferimenti della vecchia numerazione non ancora rimossi) lo
segnala nel log: la sequenza NON viene spostata in automatico, va verificata
da Impostazioni > Tecnico > Sequenze.
"""
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    cr.execute(
        """
        SELECT COUNT(*), MAX(ref::bigint)
          FROM res_partner
         WHERE ref ~ '^[0-9]+$' AND ref::bigint >= 8204
        """
    )
    count, max_ref = cr.fetchone()
    if count:
        _logger.warning(
            "Codice cliente: %s contatti hanno già un Riferimento interno >= 8204 (max %s). "
            "Verificare prima di creare nuovi contatti: la sequenza alimac.partner.ref parte da 8204.",
            count,
            max_ref,
        )
