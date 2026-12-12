import { createApp } from "vue";
import "../tailwind.css";
import PlayerReport from "./PlayerReport.vue";

frappe.provide("cricket_league.player_report");

cricket_league.player_report.mount = function (el) {
	if (el.__vue_app__) return;
	const app = createApp(PlayerReport);
	app.config.globalProperties.__ = window.__;
	app.mount(el);
};
