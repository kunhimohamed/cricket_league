// List sidebar starts hidden; once a user toggles it, Frappe keeps their choice in show_sidebar
try {
	if (localStorage.getItem("show_sidebar") === null) {
		localStorage.setItem("show_sidebar", "false");
	}
} catch (e) {
	// localStorage unavailable (e.g. blocked storage): keep Frappe's default
}
