import frappe
from frappe.model.naming import make_autoname


def execute():
	"""Rename Players created before the PLYR-.##### naming series, in creation order."""
	old_names = frappe.get_all(
		"Player",
		filters={"name": ("not like", "PLYR-%")},
		order_by="creation asc, name asc",
		pluck="name",
	)

	for old_name in old_names:
		new_name = make_autoname("PLYR-.#####", "Player")
		frappe.rename_doc("Player", old_name, new_name, force=True, show_alert=False)
