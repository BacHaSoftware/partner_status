from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestPartnerStatus(TransactionCase):
    def test_status_write_updates_blacklist(self):
        partner = self.env['res.partner'].create({
            'name': 'Partner Status Test',
            'email': 'partner-status@example.com',
        })
        partner.write({'status': 'dead'})
        self.assertTrue(self.env['mail.blacklist'].search([('email', '=', partner.email)]))
        partner.write({'status': 'active'})
        self.assertFalse(self.env['mail.blacklist'].search([('email', '=', partner.email)]))

    def test_batch_status_write_updates_each_address(self):
        partners = self.env['res.partner'].create([
            {'name': 'Batch Partner A', 'email': 'batch-a@example.com'},
            {'name': 'Batch Partner B', 'email': 'batch-b@example.com'},
        ])
        partners.write({'status': 'never_touch'})
        for partner in partners:
            self.assertTrue(self.env['mail.blacklist'].search([('email', '=', partner.email)]))
        partners.write({'status': 'active'})
        for partner in partners:
            self.assertFalse(self.env['mail.blacklist'].search([('email', '=', partner.email)]))

    def test_status_and_email_write_uses_new_address(self):
        partner = self.env['res.partner'].create({
            'name': 'Changed Email Partner', 'email': 'old-email@example.com',
        })
        partner.write({'status': 'dead', 'email': 'new-email@example.com'})
        self.assertTrue(self.env['mail.blacklist'].search([('email', '=', 'new-email@example.com')]))
        self.assertFalse(self.env['mail.blacklist'].search([('email', '=', 'old-email@example.com')]))
