# Privacy and data handling — local desktop extension

Created by Arshia Hemati (arshia.hemati@gmail.com; https://arshiahemati.com; https://github.com/AHGesports). Independent software; not affiliated with Salzburg Netz GmbH or Salzburg AG.

The local extension is for Salzburg Netz electricity meter users, including Salzburg AG electricity customers. Salzburg Netz is the network operator; Salzburg AG is an electricity supplier. The extension does not access the Salzburg AG customer portal, bills, contracts or tariffs.

- **Credentials:** The local MCP process uses your personal Salzburg Netz API key and customer/meter identifiers only to authenticate read-only profile requests to the documented Salzburg Netz HTTPS endpoint. Credentials are provided through the trusted local client's configuration. Claude Desktop marks these entries sensitive and stores them using its own host mechanisms. The creator does not receive or store your key, identifiers or readings through this local extension.
- **Recipients:** The API receives the credentials and requested date range. Your chosen AI assistant receives the requested meter readings and aggregate values; these may reveal occupancy and may be retained by that assistant according to its own terms. See [Salzburg Netz privacy notice](https://www.salzburgnetz.at/servicemenue/datenschutz.html) and [Anthropic privacy policy](https://www.anthropic.com/legal/privacy).
- **Local retention:** Readings may remain in process memory for up to 15 minutes while running; no persistent meter history or telemetry is written by the extension. The host may retain conversations; local client secret storage is separate.
- **Controls:** Disconnect/uninstall the extension, remove secrets from the client and revoke the dedicated API key in Salzburg Netz Serviceportal. Do not share meter credentials in prompts or support messages.
- **Support:** Contact the creator at arshia.hemati@gmail.com, without sending live API keys or personal meter data. This notice covers the local MCP release, not an external hosted service.
