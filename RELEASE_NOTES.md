# Partner Lifecycle Automation - Odoo 20

Module: `bhs_partner_status`
Version: `20.0.1.0.1`

## Changes

Apply blacklist changes per contact before status write.

20.0.1.0.1: contacts created as Dead or Never Touch (form, import, batch, default status) have their email blacklisted. Creation with another status never removes an address from the blacklist; missing or invalid emails are skipped. The form keeps the email editable until such a contact is first saved; before, the typed address was not saved.

## Verification

20.0.1.0.1: nine tests passed on CE/EE.

Previous release: Five focused tests covered batch and email changes; status/blacklist API passed on CE/EE. Complete Free suite: 203 tests per CE/EE edition; zero test failures or errors.

## Limits

Real v19 upgrade unverified.
