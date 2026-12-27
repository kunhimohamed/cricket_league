import { createApp } from "vue";
import TournamentTeamStatus from "./TournamentTeamStatus.vue";

frappe.provide("cricket_league.tournament_team_status");

cricket_league.tournament_team_status.mount = function (el) {
	if (el.__vue_app__) return;
	const app = createApp(TournamentTeamStatus);
	app.config.globalProperties.__ = window.__;
	app.mount(el);
};
