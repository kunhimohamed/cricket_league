import tailwindcss from "tailwindcss";
import prefixSelector from "postcss-prefix-selector";

const SCOPE = ".cl-tw";
// frappe-ui writes this with single, double or no quotes
const DARK_THEME = /^(\[data-theme=(['"]?)dark\2\])(?: (.+))?$/;

export default {
	plugins: [
		tailwindcss,
		// Tailwind/frappe-ui base styles (html font, @tailwindcss/forms inputs) are global by
		// default; confine them to our Vue roots so the rest of desk is untouched.
		// Token variables on :root / [data-theme=dark] stay global so dark mode follows desk.
		prefixSelector({
			prefix: SCOPE,
			// Only the Tailwind entry; components' own <style scoped> blocks are left alone
			includeFiles: [/tailwind\.css$/],
			transform(prefix, selector) {
				// data-theme lives on <html>, so it must sit outside the scope
				const dark = selector.match(DARK_THEME);
				if (dark) {
					return dark[3] ? `${dark[1]} ${prefix} ${dark[3]}` : selector;
				}
				if (selector.startsWith(SCOPE) || selector === ":root") {
					return selector;
				}
				if (selector === "html" || selector === "body") {
					return prefix;
				}
				return `${prefix} ${selector}`;
			},
		}),
	],
};
