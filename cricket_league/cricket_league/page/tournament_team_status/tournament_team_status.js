frappe.pages["tournament-team-status"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Tournament Team Status"),
		single_column: true,
	});

	frappe.breadcrumbs.add({
		type: "Custom",
		label: __("College League"),
		route: "/app/college-league",
	});

	// Prebuilt by Vite (frontend/vite.config.js), like the Player Report page
	frappe.require([
		"/assets/cricket_league/frontend/tournament_team_status.css",
		"/assets/cricket_league/frontend/tournament_team_status.js",
	]).then(() => {
		cricket_league.tournament_team_status.mount(page.main[0]);
	});
};
