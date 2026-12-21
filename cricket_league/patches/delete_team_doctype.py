import frappe


def execute():
	"""Team was replaced by College on Tournament Team."""
	if frappe.db.get_value("DocType", "Team", "module") == "Cricket League":
		frappe.delete_doc("DocType", "Team", force=True, ignore_missing=True)

	if not frappe.db.exists("DocType", "Team"):
		frappe.db.sql_ddl("drop table if exists `tabTeam`")
