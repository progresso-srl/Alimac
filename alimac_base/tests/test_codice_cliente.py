# Copyright 2026 Progresso Srl
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
from odoo.tests import tagged

from odoo.addons.base.tests.common import BaseCommon


@tagged("post_install", "-at_install")
class TestCodiceCliente(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Partner = cls.env["res.partner"]
        cls.sequence = cls.env.ref("alimac_base.seq_partner_ref")

    def _next(self):
        return str(self.sequence.number_next_actual)

    def test_codice_su_contatto_principale(self):
        expected = self._next()
        partner = self.Partner.create({"name": "Cliente nuovo", "is_company": True})
        self.assertEqual(partner.ref, expected)
        second = self.Partner.create({"name": "Altro cliente"})
        self.assertEqual(int(second.ref), int(expected) + 1)

    def test_niente_codice_su_contatto_figlio(self):
        parent = self.Partner.create({"name": "Azienda", "is_company": True})
        child = self.Partner.create({"name": "Mario", "parent_id": parent.id})
        delivery = self.Partner.create({"name": "Cantiere", "parent_id": parent.id, "type": "delivery"})
        self.assertFalse(child.ref)
        self.assertFalse(delivery.ref)

    def test_codice_esistente_non_consuma_sequenza(self):
        before = self.sequence.number_next_actual
        partner = self.Partner.create({"name": "Importato", "ref": "126"})
        self.assertEqual(partner.ref, "126")
        self.assertEqual(self.sequence.number_next_actual, before)

    def test_duplica_senza_copiare_codice(self):
        partner = self.Partner.create({"name": "Originale", "ref": "127"})
        copy = partner.copy()
        self.assertTrue(copy.ref)
        self.assertNotEqual(copy.ref, "127")

    def test_assegna_codice(self):
        partner = self.Partner.create({"name": "Senza codice"})
        partner.ref = False
        expected = self._next()
        partner.action_alimac_assign_ref()
        self.assertEqual(partner.ref, expected)
        # chi ha già un codice non cambia
        partner.action_alimac_assign_ref()
        self.assertEqual(partner.ref, expected)

    def test_ordinamento_numerico(self):
        names = ["Ord A", "Ord B", "Ord C", "Ord D"]
        for name, ref in zip(names, ["1261", "126", "1243", "1240"]):
            self.Partner.create({"name": name, "ref": ref})
        partners = self.Partner.search([("name", "in", names)], order="ref")
        self.assertEqual(partners.mapped("ref"), ["126", "1240", "1243", "1261"])
        partners = self.Partner.search([("name", "in", names)], order="ref desc")
        self.assertEqual(partners.mapped("ref"), ["1261", "1243", "1240", "126"])
