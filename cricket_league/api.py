import frappe


@frappe.whitelist()
def get_player_report(college=None):
	filters = {"college": college} if college else {}
	return frappe.get_list(
		"Player",
		filters=filters,
		fields=[
			"name",
			"player_name",
			"college",
			"college_pass_year",
			"eid",
			"eid_expiry_date",
			"jersey_number",
			"jersey_size",
		],
		order_by="college asc, jersey_number asc",
		limit_page_length=0,
	)
