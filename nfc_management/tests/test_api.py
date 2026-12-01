from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from nfc_management.api import PUBLIC_PROFILE_FIELDS, _split_full_name, get_profile, submit_contact_exchange


class TestPublicProfileApi(IntegrationTestCase):
	def test_public_field_allowlist_excludes_address(self):
		self.assertNotIn("address", PUBLIC_PROFILE_FIELDS)
		self.assertNotIn("owner", PUBLIC_PROFILE_FIELDS)

	@patch("nfc_management.api.frappe.db.get_value")
	def test_get_profile_queries_one_named_record(self, get_value):
		get_value.return_value = frappe._dict(name="NFC-00001", name1="Test Person")

		result = get_profile("NFC-00001")

		get_value.assert_called_once_with(
			"NFC Profile",
			"NFC-00001",
			PUBLIC_PROFILE_FIELDS,
			as_dict=True,
		)
		self.assertEqual(result.name, "NFC-00001")

	def test_get_profile_requires_an_id(self):
		with self.assertRaises(frappe.ValidationError):
			get_profile()

	def test_split_full_name(self):
		self.assertEqual(_split_full_name("Ahmed Al Mansoori"), ("Ahmed", "Al Mansoori"))
		self.assertEqual(_split_full_name("Ahmed"), ("Ahmed", ""))

	@patch("nfc_management.api.frappe.get_doc")
	@patch("nfc_management.api.frappe.get_roles")
	@patch("nfc_management.api.frappe.db.exists")
	@patch("nfc_management.api.frappe.db.get_value")
	def test_contact_exchange_assigns_profile_user(self, get_value, exists, get_roles, get_doc):
		get_value.side_effect = [
			frappe._dict(name="NFC-00001", email="sales@example.com", nfc_profile_status="On"),
			"sales@example.com",
		]
		exists.return_value = True
		get_roles.return_value = ["Sales User"]
		lead = get_doc.return_value

		result = submit_contact_exchange(
			profile="NFC-00001",
			full_name="Visitor Person",
			email="visitor@example.com",
			phone="+971 50 123 4567",
			company_name="Visitor LLC",
			message="Met at the exhibition",
		)

		self.assertTrue(result["ok"])
		get_doc.assert_called_once_with(
			{
				"doctype": "CRM Lead",
				"first_name": "Visitor",
				"last_name": "Person",
				"email": "visitor@example.com",
				"mobile_no": "+971 50 123 4567",
				"organization": "Visitor LLC",
				"lead_owner": "sales@example.com",
				"source": "Digital Business Card",
			}
		)
		lead.insert.assert_called_once_with(ignore_permissions=True)
		lead.add_comment.assert_called_once()
