from odoo.tests import Form, TransactionCase, new_test_user, tagged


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

    def _blacklisted(self, email):
        return bool(self.env['mail.blacklist'].search([('email', '=', email)]))

    def test_create_with_blocking_status_blacklists_each_address(self):
        self.env['res.partner'].create([
            {'name': 'Created Dead', 'email': 'created-dead@example.com', 'status': 'dead'},
            {'name': 'Created Never Touch', 'email': '"Never" <Created-Never@example.com>', 'status': 'never_touch'},
            {'name': 'Created Active', 'email': 'created-active@example.com'},
            {'name': 'Created Dead Without Email', 'status': 'dead'},
            {'name': 'Created Dead With Invalid Email', 'email': 'not an address', 'status': 'dead'},
        ])
        self.assertTrue(self._blacklisted('created-dead@example.com'))
        self.assertTrue(self._blacklisted('created-never@example.com'))
        self.assertFalse(self._blacklisted('created-active@example.com'))

    def test_create_with_default_status_context_blacklists(self):
        self.env['res.partner'].with_context(default_status='dead').create({
            'name': 'Default Dead', 'email': 'default-dead@example.com',
        })
        self.assertTrue(self._blacklisted('default-dead@example.com'))

    def test_form_and_import_blacklist_as_contact_creator(self):
        """A contact creator without any right on the blacklist: same result from the form and from an import."""
        creator = new_test_user(self.env, login='partner_status_creator',
                                groups='base.group_user,base.group_partner_manager')
        Partner = self.env['res.partner'].with_user(creator)
        with Form(Partner) as form:
            form.name = 'Form Dead'
            form.email = 'form-dead@example.com'
            form.status = 'dead'
        with Form(Partner) as form:
            form.name = 'Form Never Touch, status first'
            form.status = 'never_touch'
            form.email = 'form-never@example.com'
        with self.assertRaisesRegex(AssertionError, 'readonly'):
            Form(form.record).email = 'changed@example.com'
        result = Partner.load(['name', 'email', 'status'], [
            ['Import Never', 'import-never@example.com', 'Never Touch'],
            ['Import Active', 'import-active@example.com', 'Active'],
        ])
        self.assertFalse(result['messages'])
        self.assertTrue(self._blacklisted('form-dead@example.com'))
        self.assertTrue(self._blacklisted('form-never@example.com'))
        self.assertTrue(self._blacklisted('import-never@example.com'))
        self.assertFalse(self._blacklisted('import-active@example.com'))

    def test_create_with_other_status_keeps_existing_blacklist(self):
        for status in ('active', 'inactive', 'archived', False):
            email = f'opted-out-{status}@example.com'
            self.env['mail.blacklist']._add(email)
            self.env['res.partner'].create({'name': 'Opted Out', 'email': email, 'status': status})
            self.assertTrue(self._blacklisted(email), status)
