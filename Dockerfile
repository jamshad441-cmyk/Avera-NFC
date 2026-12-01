FROM custom-frappe-v16-crm:local

USER root
COPY --chown=frappe:frappe . /home/frappe/frappe-bench/apps/nfc_management

USER frappe
RUN uv pip install --quiet -e /home/frappe/frappe-bench/apps/nfc_management \
	--python /home/frappe/frappe-bench/env/bin/python
