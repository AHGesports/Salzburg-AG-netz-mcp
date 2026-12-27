# Salzburg Netz MCP for Salzburg AG electricity customers

Read your own Salzburg Netz household electricity meter in compatible AI assistants, including if Salzburg AG is your electricity supplier. Salzburg Netz is the network operator; Salzburg AG is a distinct supplier. This connector does not access Salzburg AG bills, contracts, tariffs or supplier-portal data. An independent, read-only project by **Arshia Hemati** · [arshiahemati.com](https://arshiahemati.com) · [arshia.hemati@gmail.com](mailto:arshia.hemati@gmail.com) · [GitHub profile](https://github.com/AHGesports).

Source: [AHGesports/Salzburg-AG-netz-mcp](https://github.com/AHGesports/Salzburg-AG-netz-mcp). Not affiliated with Salzburg Netz GmbH or Salzburg AG.

<!-- mcp-name: com.arshiahemati/salzburgnetz-mcp -->

## Get your own credentials

1. Sign in to the [Salzburg Netz Serviceportal](https://portal.salzburgnetz.at/) (distinct from your Salzburg AG supplier account); link the account if not already linked.
2. In your account settings, open **Mein Benutzerkonto → API Schlüssel**. Create a key choosing an expiry date. Copy it privately; don't send it in chats or support emails.
3. Find your 8-digit Kundennummer (starts with 1), and your meter's 33-character Zählpunkt (starts with AT00) or 10-digit Anlagennummer (starts with 003).
4. Key values are used directly against the [official Salzburg Netz API](https://www.salzburgnetz.at/service/serviceportal/programmierschnittstelle.html). Revoke the key in the portal when you're done. The key may authorize other provider data even though this tool only reads the profile endpoint.

## Install from source

Install Python 3.11+ and use a virtual environment:

```sh
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell instead:
# .venv\Scripts\Activate.ps1
python -m pip install .
```

Set the following environment variables in the trusted local MCP client's secure configuration: `SALZBURG_API_KEY`, `SALZBURG_CUSTOMER`, `SALZBURG_METER`. Do not put keys in command-line arguments, git-tracked files, or model prompts. If your client does not provide secret storage, launch it with your own private environment or use a local secret manager.

Configure an MCP **stdio** server pointing to the absolute path of the installed `salzburgnetz-mcp` executable, or run `python -m salzburgnetz_mcp.server` using the virtual environment's absolute Python path. For example, an environment-inheriting client:

```json
{"mcpServers":{"salzburgnetz":{"command":"/absolute/path/to/.venv/bin/python","args":["-m","salzburgnetz_mcp.server"]}}}
```

On Windows use the virtual environment's `Scripts/python.exe`. Environment inheritance differs by client; check your client's secret configuration support.

### Claude Desktop

The accompanying MCP Bundle manifest defines private install-time settings. Pack the source with the official [MCPB CLI](https://github.com/modelcontextprotocol/mcpb), then use Claude Desktop's Settings → Extensions → Advanced settings to install the local extension. The manifest uses UV to install the Python dependency. The host can store sensitive values in the OS keychain. [Claude documentation](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop).

### Claude Code and other MCP clients

Use the installed executable as a local stdio MCP. Example: `claude mcp add salzburgnetz -- /absolute/path/to/.venv/bin/salzburgnetz-mcp`. Provide credentials from private environment. Consult client docs for environment inheritance.

## Example questions

- How much electricity did I use each day over the last seven completed days?
- Which 15-minute periods had the highest usage yesterday?
- Compare usage this month to last month. Keep OBIS registers separate.
- What would this period cost at €0.25/kWh? (This rate is a hypothetical illustration, not a quoted tariff.)

## Data quality and privacy

See [the local extension privacy notice](PRIVACY.md).

No account password, write commands, billing data, analytics or telemetry. The local process sends credentials solely to the provider's fixed HTTPS profile endpoint; redirects are refused. Results contain no meter/account identifiers. They can still reveal household occupancy and are passed to your chosen AI assistant, so share them carefully. Results are cached in local process memory for 15 minutes; exiting clears the cache. Data may be delayed or incomplete, and quarter-hour resolution depends on provider settings. A day with duplicates is excluded from aggregate totals. Counts alone do not prove every expected interval is present. Use actual timestamps and quality codes; daylight saving changes expected quarter-hours (92 or 100 versus 96). Never add distinct OBIS registers together. The server queries only completed calendar days, at most 366 days at once. No automatic retries after quota errors. Actual bills include tariffs, network charges, fees and taxes; the tool is not a billing service.

## Distribution status

This is a local MCP release candidate (v0.1.1). It is not yet a listed ChatGPT or Claude directory connector. The production hosted version requires independently verified tenant authentication (OAuth 2.1 for public ChatGPT), per-account secret isolation, HTTPS domain verification, privacy review and dedicated test/demo data. See [RELEASING.md](RELEASING.md). **Do not expose a shared local instance or use your own household key in a public deployment.**

## License

MIT; see [LICENSE](LICENSE).
