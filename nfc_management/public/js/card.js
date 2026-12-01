const card = document.querySelector("#nfc-card");

function vcardText(value) {
	return value.replaceAll("\\", "\\\\").replace(/\r\n|\r|\n/g, "\\n")
		.replaceAll(";", "\\;").replaceAll(",", "\\,");
}

document.querySelector("#save-contact").addEventListener("click", () => {
	const { name, company, title, email, phone, profile } = card.dataset;
	const lines = ["BEGIN:VCARD", "VERSION:3.0", `FN:${vcardText(name)}`, `N:${vcardText(name)};;;;`];
	for (const [key, value] of [["ORG", company], ["TITLE", title], ["EMAIL", email], ["TEL", phone]]) {
		if (value) lines.push(`${key}:${vcardText(value)}`);
	}
	lines.push("END:VCARD", "");
	const url = URL.createObjectURL(new Blob([lines.join("\r\n")], { type: "text/vcard;charset=utf-8" }));
	const link = document.createElement("a");
	link.href = url;
	link.download = `${profile}.vcf`;
	link.click();
	setTimeout(() => URL.revokeObjectURL(url), 1000);
});

const form = document.querySelector("#contact-exchange");
if (form) {
	const button = form.querySelector("button");
	const status = document.querySelector("#exchange-status");
	button.disabled = false;
	form.addEventListener("submit", async (event) => {
		event.preventDefault();
		if (button.disabled) return;
		button.disabled = true;
		status.textContent = "Sending…";
		const headers = { "Content-Type": "application/json", Accept: "application/json" };
		if (form.dataset.csrf) headers["X-Frappe-CSRF-Token"] = form.dataset.csrf;

		try {
			const body = { ...Object.fromEntries(new FormData(form)), profile: card.dataset.profile };
			const response = await fetch("/api/method/nfc_management.api.submit_contact_exchange", {
				method: "POST",
				headers,
				body: JSON.stringify(body),
			});
			if (!response.ok || (await response.json()).message?.ok !== true) {
				throw new Error("Contact submission failed");
			}
			form.reset();
			status.textContent = "Thanks. Your contact details were shared.";
		} catch {
			status.textContent = "We couldn’t share your contact details. Please try again.";
		} finally {
			button.disabled = false;
		}
	});
}
