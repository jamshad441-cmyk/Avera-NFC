import re

import frappe
from frappe import _
from frappe.utils import validate_email_address


PUBLIC_PROFILE_FIELDS = (
	"name",
	"name1",
	"designation",
	"email",
	"mobile_number",
	"phone_number",
	"portfolio",
	"company_name",
	"website",
	"instagram",
	"facebook",
	"linkedin",
	"youtube",
	"google_maps",
	"profile_photo",
)


@frappe.whitelist(allow_guest=True, methods=["GET"])
def get_profile(profile: str | None = None) -> dict:
	"""Return the explicitly approved public fields for one NFC Profile."""
	if not profile:
		frappe.throw(_("Profile is required"), frappe.ValidationError)

	profile_data = frappe.db.get_value(
		"NFC Profile",
		profile,
		PUBLIC_PROFILE_FIELDS,
		as_dict=True,
	)
	if not profile_data:
		frappe.throw(_("Profile not found"), frappe.DoesNotExistError)

	return profile_data


def _clean(value: str | None, max_length: int) -> str:
	return (value or "").strip()[:max_length]


def _split_full_name(full_name: str) -> tuple[str, str]:
	parts = full_name.split(maxsplit=1)
	return parts[0], parts[1] if len(parts) > 1 else ""


@frappe.whitelist(allow_guest=True, methods=["POST"])
def submit_contact_exchange(
	profile: str | None = None,
	full_name: str | None = None,
	email: str | None = None,
	phone: str | None = None,
	company_name: str | None = None,
	message: str | None = None,
) -> dict:
	"""Create a CRM Lead and assign it to the user represented by an NFC profile."""
	profile = _clean(profile, 140)
	full_name = _clean(full_name, 100)
	email = _clean(email, 255)
	phone = _clean(phone, 40)
	company_name = _clean(company_name, 150)
	message = _clean(message, 1000)

	if not profile or not full_name or not email:
		frappe.throw(_("Profile, full name, and email are required"), frappe.ValidationError)
	if not re.fullmatch(r"NFC-[A-Za-z0-9-]+", profile):
		frappe.throw(_("Invalid NFC profile"), frappe.ValidationError)
	validate_email_address(email, throw=True)

	profile_data = frappe.db.get_value(
		"NFC Profile",
		profile,
		("name", "email", "nfc_profile_status"),
		as_dict=True,
	)
	if not profile_data or profile_data.nfc_profile_status == "Off":
		frappe.throw(_("NFC profile not found"), frappe.DoesNotExistError)

	owner_email = (profile_data.email or "").strip()
	lead_owner = frappe.db.get_value(
		"User",
		{"email": owner_email, "enabled": 1},
		"name",
	)
	crm_roles = {"Sales User", "Sales Manager", "System Manager"}
	if not lead_owner or not crm_roles.intersection(frappe.get_roles(lead_owner)):
		frappe.log_error(
			title="NFC contact exchange has no CRM user",
			message=f"NFC Profile {profile} has no enabled User matching {owner_email}",
		)
		frappe.throw(_("This card is not configured to receive contacts"), frappe.ValidationError)

	first_name, last_name = _split_full_name(full_name)
	lead_data = {
		"doctype": "CRM Lead",
		"first_name": first_name,
		"last_name": last_name,
		"email": email,
		"mobile_no": phone,
		"organization": company_name,
		"lead_owner": lead_owner,
	}
	if frappe.db.exists("CRM Lead Source", "Digital Business Card"):
		lead_data["source"] = "Digital Business Card"

	lead = frappe.get_doc(lead_data)
	lead.insert(ignore_permissions=True)

	comment = f"Contact submitted through digital business card {profile}."
	if message:
		comment += f"\n\nMessage:\n{message}"
	lead.add_comment("Comment", text=comment)

	return {"ok": True}
