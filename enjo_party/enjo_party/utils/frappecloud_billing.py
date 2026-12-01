import requests

import frappe
from frappe.integrations.frappe_providers.frappecloud_billing import (
	get_base_url,
	get_headers,
	get_site_name,
)
from frappe.utils import cint


@frappe.whitelist()
def current_site_info():
	"""Frappe Cloud Billing-Aufruf; bei Verbindungsproblemen still abbrechen (kein Desk-Popup)."""
	try:
		request = requests.post(
			f"{get_base_url()}/api/method/press.saas.api.site.info",
			headers=get_headers(),
			timeout=15,
		)
	except requests.RequestException:
		frappe.log_error(
			title="Frappe Cloud site.info failed",
			message=frappe.get_traceback(),
		)
		return None

	if request.status_code == 200:
		res = request.json().get("message")
		if not res:
			return None

		return {
			**res,
			"site_name": get_site_name(),
			"base_url": get_base_url(),
			"setup_complete": cint(frappe.get_system_settings("setup_complete")),
		}

	frappe.log_error(
		title=f"Frappe Cloud site.info HTTP {request.status_code}",
		message=request.text or "",
	)
	return None