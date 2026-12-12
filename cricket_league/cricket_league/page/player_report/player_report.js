frappe.pages["player-report"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Player Report"),
		single_column: true,
	});

	frappe.require("player_report.bundle.js").then(() => {
		cricket_league.player_report.mount(page.main[0]);
	});
};
