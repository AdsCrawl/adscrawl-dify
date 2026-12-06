# AdsCrawl for Dify

**Author:** adscrawl  
**Version:** 0.0.3
**Type:** Tool plugin

Bring AdsCrawl's browser-rendered page extraction into Dify workflows and agents.

## Tools

- **Render Page** calls AdsCrawl `POST /html` to return HTML, readable Markdown, or structured JSON. It can optionally wait for a CSS selector and supports the documented `load`, `domcontentloaded`, and `networkidle` wait strategies.
- **Extract Fields** calls AdsCrawl `POST /spa-extract` in `extract` mode. Provide a JSON object mapping output names to CSS selectors, for example `{"title":"h1","price":".price"}`.

Both tools use the AdsCrawl HTTPS API and return results to the calling Dify app. Requests may consume AdsCrawl credits. The plugin makes one API request per tool invocation and does not automatically retry.

## Setup

1. Create or sign in to an AdsCrawl account and create an API key in the [AdsCrawl dashboard](https://app.adscrawl.net/dashboard/keys).
2. Install the plugin in Dify and configure the **AdsCrawl API key** in the provider credentials form. Keep the key in that secret field; do not put it in a prompt or target URL.
3. Use the Render Page or Extract Fields tool in an Agent or Workflow.

The API key is sent as `x-api-key` only to `https://api.adscrawl.net` over HTTPS. See the [AdsCrawl authentication guide](https://api.adscrawl.net/auth.md).

## Safety and limits

These tools fetch user-provided URLs through AdsCrawl's browser service. Only complete HTTP(S) URLs on ports 80 or 443 are accepted; embedded credentials, localhost, private IP literals, and local hostnames are rejected. The plugin bounds navigation timeouts to 90 seconds and results to 1 MiB. It does not accept cookies, user-supplied proxy credentials, or CDP/browser-control commands. AdsCrawl's service may apply its documented managed routing. Do not use the plugin to bypass access controls or collect data without permission; follow the [AdsCrawl Terms of Service](https://www.adscrawl.net/terms-of-service/) and the target site's terms and privacy requirements. Avoid URLs or page content containing passwords, API keys, or sensitive personal data.

## Documentation and support

- [AdsCrawl Browser Tasks API](https://www.adscrawl.net/docs/browser-tasks/)
- [AdsCrawl Privacy Policy](https://www.adscrawl.net/privacy-policy/)
- Support: [support@adscrawl.net](mailto:support@adscrawl.net)

**Source repository:** [https://github.com/AdsCrawl/adscrawl-dify](https://github.com/AdsCrawl/adscrawl-dify)

## API update and source installation

Use version 0.0.3 or newer for the capture options below. Install the versioned `.difypkg` from [GitHub Releases](https://github.com/AdsCrawl/adscrawl-dify/releases), or build it with the official Dify plugin CLI (`dify plugin package .`) and install through Dify's local plugin upload. Marketplace availability is subject to Dify review; check the displayed version before installing.

Render Page now accepts `formats_json`, a JSON array such as `["markdown", {"type":"json","prompt":"Extract product names","schema":{"type":"object"}}]`. When supplied, it replaces `content_mode` in the request; the API never receives both fields. The JSON tool message contains the entire output envelope under `result`. A screenshot format returns a public image URL, not downloaded bytes.

Use `extraction_mode` (`page` or `article`), `only_main_content`, `max_age` in milliseconds, `store_in_cache`, and `full_page` for capture control. Explicit false and zero values are preserved. `max_age: 0` skips cache reads; `store_in_cache: false` skips writes. Markdown defaults to page mode; JSON returns any top-level object, without fixed Readability fields.

The plugin retains its 1 MiB result limit and 1–90 second task limit (default 60 seconds). HTTP waits add 40 seconds for delivery; the runner allows 150 seconds. No request is retried automatically.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Tests use mocked responses and do not call AdsCrawl.

### 0.0.3 marketplace metadata

Adds the required `search` and `rag` marketplace tags. Runtime behavior is unchanged from 0.0.2. Earlier packages remain available in GitHub Releases.
