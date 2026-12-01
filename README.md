### NFC Management

Secure public API for ERPNext NFC profiles.

The app installs the `NFC Profile` DocType and exposes a guest endpoint for
approved public fields:

```text
GET /api/method/nfc_management.api.get_profile?profile=NFC-00001
```

The endpoint performs an exact-name lookup and uses a fixed field allow-list.
It does not expose the street address, document owner, permissions, or any
other DocType metadata.

### Installation

For the local Docker stack, build the derivative image and start Compose with
the included override:

```text
docker build -t custom-frappe-v16-crm-nfc:local .
docker compose -f <frappe-docker>/pwd.yml -f compose.nfc.yml up -d
docker exec <backend-container> bench --site frontend install-app nfc_management
```

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app --branch feature/nfc-management nfc_management https://github.com/jamshad441-cmyk/Avera-NFC.git
bench --site <site-name> install-app nfc_management
```

On Frappe Cloud, add the branch as a custom app on the Version 16 private
bench, deploy the bench update, then install NFC Management on the site.
On a saved NFC Profile, use **Open Card** or **Copy Link**. The public card
is hosted on this ERPNext site at `/card/<profile-id>`. Program the full HTTPS
link into the NFC tag or use it in a QR code.

Enter the mobile number with its international country code for WhatsApp.
Contact exchange requires Frappe CRM and an enabled CRM user whose email
matches the profile email.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/nfc_management
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
