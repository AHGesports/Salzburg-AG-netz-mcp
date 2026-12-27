# Release checklist

- Run tests before committing. Publish only this clean directory to a new GitHub repository under the creator's account. Never include API keys, real meter IDs, real CSVs, or a copy of a private deployment.
- Publish Python package on PyPI only after package name and account ownership are verified. The official MCP registry requires a public package or remote endpoint and namespace verification. For `com.arshiahemati/salzburgnetz-mcp`, authenticate the creator's domain, then publish server metadata listing the actual package and environment variables. [Registry guide](https://modelcontextprotocol.io/registry/about) and [authentication](https://modelcontextprotocol.io/registry/authentication).
- Claude Desktop: validate and pack using the official MCPB CLI, test the actual bundle in Desktop, then submit through the [local desktop extension submission form](https://clau.de/desktop-extention-submission), linked in [Claude's guide](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop). Sensitive configuration is held by the host's secure storage. Link the creator's public source, security/privacy notice and independent attribution. Verify provider authorization and [Claude directory policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy) before making any policy attestation. Do not claim directory approval or a verified Desktop installation until actually confirmed.
- ChatGPT: public remote MCP directory submissions require stable HTTPS endpoint and OAuth 2.1 for protected data. User-supplied fixed API key authentication is not supported by public remote submissions. Separate OAuth identity from the encrypted per-account Salzburg Netz credentials; never pass the upstream API key through model-visible tool inputs, give clients access to another tenant's rows, or log identifiers. Require authenticated tenant identity for every tool call, rate-limit by account, support disconnect/revocation and key rotation, and verify isolation with two distinct test accounts. Review legal and privacy requirements before deployment. An extension that runs locally on desktop has a distinct approval path.
- OpenAI public remote directory rules restrict unofficial connectors and collection of credentials; verify permission and an approved credential flow before any remote submission. Public remote submission requires verified publishing identity, domain proof, privacy documentation, review credentials for a synthetic test account, five positive and three negative test cases, and a walkthrough. [OpenAI guide](https://developers.openai.com/plugins/deploy/submission), [authentication](https://developers.openai.com/plugins/build/auth).

## Suggested review tests

Positive: setup configuration status; daily totals for synthetic fixture; interval-level peak; date range summary; DST count correctness.
Negative: invalid date range; missing credentials; attempting a foreign meter or different endpoint. Reject any such request and never return credentials.

## GitHub commands (after author authentication)

Create a new public repository only after signing into the intended account. From this clean release directory:

```sh
git init -b main
git add .
git commit -m "Initial release of Salzburg Netz MCP"
gh repo create salzburgnetz-mcp --public --source=. --remote=origin --push
```

Include the validated MCPB file as a GitHub Release asset after Desktop installation testing. The creator's target PyPI distribution and registry namespace have not been claimed yet; verify ownership before publishing.

## Listing description

Independent read-only Salzburg Netz smart meter analysis for Salzburg AG electricity customers. Salzburg Netz is the network operator; Salzburg AG is an electricity supplier. No access to Salzburg AG bills, tariff details, contracts or account. Not affiliated with either company.
