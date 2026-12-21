# Copyright (c) 2026, Quark Cyber Systems and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class TournamentTeam(Document):
	def validate(self):
		self.validate_duplicate_team()
		self.validate_players()

	def validate_duplicate_team(self):
		filters = {"tournament": self.tournament, "college": self.college}
		if not self.is_new():
			filters["name"] = ("!=", self.name)

		duplicate = frappe.db.exists("Tournament Team", filters)
		if duplicate:
			tournament_name = frappe.db.get_value("Tournament", self.tournament, "tournament_name")
			frappe.throw(_("College {0} is already registered in {1}").format(self.college, tournament_name))

	def validate_players(self):
		player_details = {
			p.name: p
			for p in frappe.get_list(
				"Player",
				filters={"name": ("in", [row.player for row in self.players] or [""])},
				fields=["name", "college", "disabled"],
			)
		}
		players = set()

		for row in self.players:
			if row.player in players:
				frappe.throw(_("Row {0}: Player {1} is added more than once").format(row.idx, row.player_name or row.player))
			players.add(row.player)

			player = player_details.get(row.player)
			if player and player.disabled:
				frappe.throw(_("Row {0}: Player {1} is disabled").format(row.idx, row.player_name or row.player))

			if not player or player.college != self.college:
				frappe.throw(
					_("Row {0}: Player {1} does not belong to {2}").format(
						row.idx, row.player_name or row.player, self.college
					)
				)

