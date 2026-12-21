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
		filters = {"tournament": self.tournament, "team": self.team}
		if not self.is_new():
			filters["name"] = ("!=", self.name)

		duplicate = frappe.db.exists("Tournament Team", filters)
		if duplicate:
			frappe.throw(_("Team {0} is already registered in {1}").format(self.team, self.tournament))

	def validate_players(self):
		registered_elsewhere = self.get_players_in_other_teams()
		players, jersey_numbers = set(), set()

		for row in self.players:
			if row.player in players:
				frappe.throw(_("Row {0}: Player {1} is added more than once").format(row.idx, row.player_name or row.player))
			players.add(row.player)

			if row.player in registered_elsewhere:
				frappe.throw(
					_("Row {0}: Player {1} is already registered with {2}").format(
						row.idx, row.player_name or row.player, registered_elsewhere[row.player]
					)
				)

			if row.jersey_number is not None and row.jersey_number < 0:
				frappe.throw(_("Row {0}: Jersey Number cannot be negative").format(row.idx))

			if row.jersey_number:
				if row.jersey_number in jersey_numbers:
					frappe.throw(
						_("Row {0}: Jersey Number {1} is already taken").format(row.idx, row.jersey_number)
					)
				jersey_numbers.add(row.jersey_number)

	def get_players_in_other_teams(self):
		"""Map of player -> Tournament Team for other teams in the same tournament."""
		other_teams = frappe.get_all(
			"Tournament Team",
			filters={"tournament": self.tournament, "name": ("!=", self.name)},
			pluck="name",
		)
		if not other_teams:
			return {}

		rows = frappe.get_all(
			"Team Player",
			filters={"parenttype": "Tournament Team", "parent": ("in", other_teams)},
			fields=["player", "parent"],
		)
		return {row.player: row.parent for row in rows}
