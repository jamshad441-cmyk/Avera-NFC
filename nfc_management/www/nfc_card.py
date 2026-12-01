import re
from urllib.parse import urlsplit

import frappe
from frappe.sessions import get_csrf_token

from nfc_management.api import PUBLIC_PROFILE_FIELDS

no_cache = 1


def public_url(value):
	value = (value or "").strip()
	try:
		url = urlsplit(value)
	except ValueError:
		return ""
	return value if url.scheme in {"http", "https"} and url.hostname else ""


def get_context(context):
	profile_id = frappe.form_dict.get("profile_id")
	if not isinstance(profile_id, str) or not re.fullmatch(r"NFC-[A-Za-z0-9-]{1,136}", profile_id):
		raise frappe.PageDoesNotExistError

	fields = (*PUBLIC_PROFILE_FIELDS, "nfc_profile_status")
	profile = frappe.db.get_value("NFC Profile", profile_id, fields, as_dict=True)
	if not profile or profile.nfc_profile_status == "Off":
		raise frappe.PageDoesNotExistError

	context.card = profile
	context.title = profile.name1 or "Digital Business Card"
	context.phone = re.sub(r"[^+0-9]", "", profile.mobile_number or profile.phone_number or "")
	context.whatsapp = re.sub(r"[^0-9]", "", context.phone)
	photo = profile.profile_photo or ""
	context.photo = (
		photo if photo.startswith("/files/") else public_url(photo)
	)
	context.links = [
		(label, url)
		for label, field in (
			("Website", "website"), ("Portfolio", "portfolio"), ("LinkedIn", "linkedin"),
			("Instagram", "instagram"), ("Facebook", "facebook"), ("YouTube", "youtube"),
			("Google Maps", "google_maps"),
		)
		if (url := public_url(profile.get(field)))
	]
	context.contact_exchange = bool(frappe.db.exists("DocType", "CRM Lead"))
	context.csrf_token = get_csrf_token()
