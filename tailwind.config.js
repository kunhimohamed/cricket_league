import frappeUIPreset, { content as frappeUIContent } from "frappe-ui/tailwind";

/** @type {import('tailwindcss').Config} */
export default {
	presets: [frappeUIPreset],
	content: ["./frontend/**/*.{vue,js,ts}", ...frappeUIContent],
	// Preflight is kept (frappe-ui relies on it); postcss.config.js confines it to .cl-tw
	// Scope utilities to our Vue roots so they win over Bootstrap without leaking into desk
	important: ".cl-tw",
};
