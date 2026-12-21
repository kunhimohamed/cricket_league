// Copyright (c) 2026, Quark Cyber Systems and contributors
// For license information, please see license.txt

frappe.ui.form.on("Tournament Team", {
	setup(frm) {
		frm.set_query("player", "players", () => {
			if (!frm.doc.college) {
				frappe.throw(__("Please select a College first"));
			}
			return {
				filters: {
					college: frm.doc.college,
					disabled: 0,
				},
			};
		});
	},
});
