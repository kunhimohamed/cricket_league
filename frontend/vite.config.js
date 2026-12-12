import path from "node:path";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// Desk's esbuild can't compile frappe-ui (TypeScript SFC prop types), so desk pages that use
// frappe-ui are prebuilt here into plain IIFE assets and loaded with frappe.require().
// `bench build` runs this through the "build" script in package.json.
export default defineConfig({
	plugins: [vue()],
	define: {
		"process.env.NODE_ENV": JSON.stringify("production"),
	},
	build: {
		outDir: path.resolve(__dirname, "../cricket_league/public/frontend"),
		emptyOutDir: true,
		lib: {
			entry: path.resolve(__dirname, "player_report/main.js"),
			name: "cricket_league_player_report",
			formats: ["iife"],
			fileName: () => "player_report.js",
		},
		rollupOptions: {
			output: { assetFileNames: "player_report[extname]" },
		},
	},
});
