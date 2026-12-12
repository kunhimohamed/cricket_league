frappe.pages["player-report"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Player Report"),
		single_column: true,
	});

	frappe.breadcrumbs.add({
		type: "Custom",
		label: __("College League"),
		route: "/app/college-league",
	});

	// Prebuilt by Vite (frontend/vite.config.js) since desk's esbuild can't compile frappe-ui
	frappe.require([
		"/assets/cricket_league/frontend/player_report.css",
		"/assets/cricket_league/frontend/player_report.js",
	]).then(() => {
		cricket_league.player_report.mount(page.main[0]);
	});
};
