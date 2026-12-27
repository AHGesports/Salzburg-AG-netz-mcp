# Security

Report vulnerabilities privately to Arshia Hemati at arshia.hemati@gmail.com; do not include live credentials or electricity readings. Revoke a leaked API key immediately in the Salzburg Netz Serviceportal.

Threat model: a local, single-user stdio process, with trusted local configuration. Credentials must not enter assistant prompts. No network listener, telemetry, writes to Salzburg Netz, access to Salzburg AG billing/tariff systems, or runtime downloads by the server itself. Package installation downloads dependencies. The fixed HTTPS upstream is the only service contacted by read tools. API redirects are rejected. The upstream account key may authorize more data than this server queries. The assistant and the MCP client can retain tool outputs under their own privacy policies. Do not expose this instance as a public remote service.
