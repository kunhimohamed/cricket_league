import frappe
from frappe import _
from frappe.utils import cint, format_date, getdate


@frappe.whitelist()
def get_player_report(validity_date, college=None, player=None, eid_status=None, start=0, page_length=0):
	filters = _get_filters(validity_date, college, player, eid_status)
	total = frappe.get_list("Player", filters=filters, fields=["count(name) as total"])[0].total
	return {
		"data": _get_players(validity_date, filters, cint(start), cint(page_length)),
		"total": total,
	}


def _get_filters(validity_date, college=None, player=None, eid_status=None):
	if not validity_date:
		frappe.throw(_("Validity Date is mandatory"))

	# Disabled players are left out of the report and the Excel export
	filters = [["disabled", "=", 0]]
	if college:
		filters.append(["college", "=", college])
	if player:
		filters.append(["name", "=", player])

	# Same rules as eid_status in _get_players, applied in SQL so paging and totals match
	validity_date = getdate(validity_date)
	if eid_status == "Valid":
		filters.append(["eid_expiry_date", ">=", validity_date])
	elif eid_status == "Expired":
		# Frappe compares an empty date as 0001-01-01, so exclude empty ones explicitly
		filters.append(["eid_expiry_date", "is", "set"])
		filters.append(["eid_expiry_date", "<", validity_date])
	elif eid_status == "Not Valid":
		# Expired or Missing: the empty-as-0001-01-01 comparison includes empty dates here
		filters.append(["eid_expiry_date", "<", validity_date])
	elif eid_status == "Missing":
		filters.append(["eid_expiry_date", "is", "not set"])
	return filters


def _get_players(validity_date, filters, start=0, page_length=0):
	validity_date = getdate(validity_date)
	players = frappe.get_list(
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
		# name breaks ties so pages don't overlap when jersey numbers repeat
		order_by="college asc, jersey_number asc, name asc",
		limit_start=start,
		limit_page_length=page_length,
	)

	college_codes = dict(frappe.get_all("College", fields=["name", "college_code"], as_list=True))
	for p in players:
		p.college_code = college_codes.get(p.college)
		if not p.eid_expiry_date:
			p.eid_status = "Missing"
		elif p.eid_expiry_date < validity_date:
			p.eid_status = "Expired"
		else:
			p.eid_status = "Valid"

	return players


@frappe.whitelist()
def download_player_report(validity_date, college=None, player=None, eid_status=None):
	from frappe.utils.xlsxutils import make_xlsx

	# Excel always exports every matching player, not just the loaded pages
	players = _get_players(validity_date, _get_filters(validity_date, college, player, eid_status))
	rows = [
		[
			_("#"),
			_("Player Name"),
			_("College Code"),
			_("College"),
			_("Pass Year"),
			_("EID"),
			_("EID Expiry"),
			_("EID Status"),
			_("Jersey No."),
			_("Jersey Size"),
		]
	]
	for i, p in enumerate(players, 1):
		rows.append(
			[
				i,
				p.player_name,
				p.college_code,
				p.college,
				p.college_pass_year,
				p.eid,
				format_date(p.eid_expiry_date) if p.eid_expiry_date else None,
				_(p.eid_status),
				p.jersey_number,
				p.jersey_size,
			]
		)

	xlsx = make_xlsx(rows, "Player Report")
	frappe.response.filename = f"Player Report {validity_date}.xlsx"
	frappe.response.filecontent = xlsx.getvalue()
	frappe.response.type = "binary"


@frappe.whitelist()
def get_tournament_team_status(tournament, college=None):
	if not tournament:
		frappe.throw(_("Tournament is mandatory"))

	filters = {"tournament": tournament}
	if college:
		filters["college"] = college

	teams = frappe.get_list(
		"Tournament Team",
		filters=filters,
		fields=["name", "college", "college_code"],
		order_by="college asc",
	)
	if not teams:
		return []

	rows = frappe.get_list(
		"Team Player",
		parent_doctype="Tournament Team",
		filters={"parent": ("in", [t.name for t in teams])},
		fields=["parent", "player", "player_name", "jersey_number", "player_role"],
		order_by="idx asc",
	)
	player_details = {
		p.name: p
		for p in frappe.get_list(
			"Player",
			filters={"name": ("in", list({r.player for r in rows}) or [""])},
			fields=["name", "jersey_number", "eid_expiry_date"],
		)
	}

	today = getdate()
	players_by_team = {}
	for r in rows:
		player = player_details.get(r.player) or frappe._dict()
		# Tournament jersey first, falling back to the Player master
		r.jersey_number = r.jersey_number or player.jersey_number
		r.eid_expiry_date = player.eid_expiry_date
		if not r.eid_expiry_date:
			r.eid_status = "Missing"
		elif r.eid_expiry_date < today:
			r.eid_status = "Expired"
		else:
			r.eid_status = "Valid"
		players_by_team.setdefault(r.parent, []).append(r)

	for t in teams:
		t.players = players_by_team.get(t.name, [])

	return teams
