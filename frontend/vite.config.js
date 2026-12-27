import path from "node:path";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// Desk's esbuild can't compile frappe-ui (TypeScript SFC prop types), so desk pages that use
// frappe-ui are prebuilt here into plain IIFE assets and loaded with frappe.require().
// `bench build` runs this through the "build" script in package.json.
// IIFE builds take a single entry, so the script builds each page with PAGE set.
const PAGES = {
	player_report: "cricket_league_player_report",
	tournament_team_status: "cricket_league_tournament_team_status",
};
const page = process.env.PAGE || "player_report";
if (!PAGES[page]) {
	throw new Error(`Unknown PAGE "${page}"`);
}

export default defineConfig({
	plugins: [vue()],
	define: {
		"process.env.NODE_ENV": JSON.stringify("production"),
	},
	build: {
		outDir: path.resolve(__dirname, "../cricket_league/public/frontend"),
		// Pages share outDir, so a build must not wipe the other pages' assets
		emptyOutDir: false,
		lib: {
			entry: path.resolve(__dirname, `${page}/main.js`),
			name: PAGES[page],
			formats: ["iife"],
			fileName: () => `${page}.js`,
		},
		rollupOptions: {
			output: { assetFileNames: `${page}[extname]` },
		},
	},
});
