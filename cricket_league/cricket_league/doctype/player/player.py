# Copyright (c) 2026, Quark Cyber Systems and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class Player(Document):
	def validate(self):
		if self.jersey_number is not None and self.jersey_number < 0:
			frappe.throw(_("Jersey Number cannot be negative"))

		if self.jersey_number and self.college:
			duplicate = frappe.db.exists(
				"Player",
				{"college": self.college, "jersey_number": self.jersey_number, "name": ("!=", self.name)},
			)
			if duplicate:
				frappe.throw(
					_("Jersey Number {0} is already taken in {1}").format(self.jersey_number, self.college)
				)
