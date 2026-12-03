# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tools import mute_logger

from odoo.addons.base.tests.common import BaseCommon

from ..hooks import _migrate_operator


@tagged("post_install", "-at_install")
class TestEffettuataDa(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env["product.product"].create({"name": "Granulato", "is_storable": True})
        cls.mrp_user = cls.env["res.users"].create(
            {
                "name": "Capo reparto",
                "login": "capo_reparto_alimac",
                "group_ids": [(6, 0, [cls.env.ref("mrp.group_mrp_user").id])],
            }
        )

    def _mo(self, **vals):
        return self.env["mrp.production"].create({"product_id": self.product.id, **vals})

    def test_utente_produzione_gestisce_elenco(self):
        Operator = self.env["alimac.mrp.operator"].with_user(self.mrp_user)
        mario = Operator.create({"name": "Mario"})
        mario.name = "Mario R."
        mo = self._mo().with_user(self.mrp_user)
        mo.alimac_operator_id = mario
        self.assertEqual(mo.alimac_operator_id.name, "Mario R.")
        # archiviato: sparisce dalla scelta ma resta sugli ordini
        mario.active = False
        self.assertNotIn(mario, Operator.search([]))
        self.assertEqual(mo.alimac_operator_id, mario)

    def test_nome_unico(self):
        self.env["alimac.mrp.operator"].create({"name": "Luca"})
        with self.assertRaises(IntegrityError), mute_logger("odoo.sql_db"):
            self.env["alimac.mrp.operator"].create({"name": "Luca"})
            self.env.flush_all()

    def test_migrazione_da_studio(self):
        cr = self.env.cr
        cr.execute("ALTER TABLE mrp_production ADD COLUMN IF NOT EXISTS x_studio_effettuata_da varchar")
        mo1, mo2, mo3 = self._mo(), self._mo(), self._mo()
        self.env.flush_all()
        cr.execute("UPDATE mrp_production SET x_studio_effettuata_da = 'Operatore 1' WHERE id IN %s", ((mo1.id, mo2.id),))
        cr.execute("UPDATE mrp_production SET x_studio_effettuata_da = ' Operatore 2 ' WHERE id = %s", (mo3.id,))
        _migrate_operator(self.env)
        self.assertEqual(mo1.alimac_operator_id.name, "Operatore 1")
        self.assertEqual(mo1.alimac_operator_id, mo2.alimac_operator_id)
        self.assertEqual(mo3.alimac_operator_id.name, "Operatore 2")
        # rieseguita non crea doppioni
        _migrate_operator(self.env)
        self.assertEqual(self.env["alimac.mrp.operator"].search_count([("name", "like", "Operatore")]), 2)
