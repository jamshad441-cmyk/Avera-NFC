frappe.ui.form.on("Employee", {
	refresh(frm) {
		if (frm.is_new() || !frappe.model.can_create("NFC Profile")) {
			return;
		}

		frm.add_custom_button(__("Create NFC Card"), () => {
			const employee = frm.doc;
			const profileFields = {
				name1: employee.employee_name,
				designation: employee.designation,
				company_name: employee.company,
				email: employee.company_email,
				mobile_number: employee.cell_number,
			};

			if (employee.image && !employee.image.startsWith("/private/")) {
				profileFields.profile_photo = employee.image;
			}

			return frappe.new_doc("NFC Profile", {}, (profile) => {
				for (const [field, value] of Object.entries(profileFields)) {
					if (value) {
						profile[field] = value;
					}
				}
			});
		});
	},
});
