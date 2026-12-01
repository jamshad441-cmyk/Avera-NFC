frappe.ui.form.on("NFC Profile", {
	refresh(frm) {
		if (frm.is_new()) return;

		const url = new URL(`/card/${encodeURIComponent(frm.doc.name)}`, "https://cards.avera-iot.com");
		frm.add_custom_button(__("Open Card"), () => window.open(url.href, "_blank", "noopener"));
		frm.add_custom_button(__("Copy Link"), () => frappe.utils.copy_to_clipboard(url.href));
	},
});
