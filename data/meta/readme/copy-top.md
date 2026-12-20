# copy.top mcp server

A free smart money and wallet tracker for AI agents: top traders' PnL leaderboard, live trades and alerts on Solana, pump.fun and Hyperliquid.

The copy.top MCP server gives any AI agent access to what copy.top tracks: which traders are winning on fomo, pump.fun and hyperliquid, what they are buying right now, and alerts when several top traders buy the same coin. The same data is a free REST API (no key): `https://copy.top/v1`.

- **Address:** `https://copy.top/mcp` (streamable http, without `www`)
- **No key needed:** 21 tools and 7 prompts, hyperliquid included, 20 calls a minute
- **With a free api key:** 60 calls a minute, alert webhooks, and paper trading: an agent can copy traders, buy and sell on a virtual balance, nothing is spent
- **Real trading is opt-in:** only if the key's owner turns it on at https://copy.top/account#api, within a budget they set and confirm on Telegram; every action sends them a Telegram message. Without a key, nothing can see an account, place an order or touch a wallet. How it works: https://copy.top/docs/execution
- **Official MCP registry:** `top.copy/mcp`
- **Docs:** https://copy.top/docs (every page also in Markdown: add `.md`), setup page: https://copy.top/agents

This repository holds the docs and examples. The server itself is hosted by copy.top: there is nothing to install or run.

## Connect

Claude Code:

```sh
claude mcp add --transport http copytop https://copy.top/mcp
```

Cursor, Claude Desktop and any other MCP client:

```json
{
  "mcpServers": {
    "copytop": { "type": "http", "url": "https://copy.top/mcp" }
  }
}
```

With an api key, add the header `Authorization: Bearer YOUR_KEY`.

As an agent skill:

```sh
npx skills add copydottop/skills
```

## Guides

- [pump.fun api for top traders](https://copy.top/pumpfun-api): leaderboard by realized pnl, wallet pnl, live trades, no key
- [hyperliquid api](https://copy.top/hyperliquid-api): the leaderboard, top traders and their positions
- [fomo traders api](https://copy.top/fomo-api)
- [smart money api, an alternative to the Nansen API](https://copy.top/nansen-api-alternative)
- [gmgn api](https://copy.top/gmgn-api) and [birdeye api alternative](https://copy.top/birdeye-api-alternative)
- [API and MCP docs](https://copy.top/docs): one page per tool, with parameters, examples and a real answer
- [all developer guides](https://copy.top/developers) and the [OpenAPI file](https://copy.top/v1/openapi.json)

**Pricing:** free. A free key raises the limits. There is no paid plan.

## What an agent can do with it

| Goal | Ask your agent |
|---|---|
| Find traders worth following | "who are the 5 best pumpfun traders this week, and what are they holding?" |
| Spot coins early | "which coins did at least 3 top traders buy in the last 2 hours, under $5m market cap?" |
| Run an alert loop | "every minute, check for new confluence alerts and message me the ones above $10k" |
| Check a coin before buying | "which top traders hold this token, and are they selling?" |
| Follow the money | "where did top trader money move in the last hour?" |
| Read hyperliquid perps | "what are the top hyperliquid traders long and short right now?" |

## Tools

Without a key:

| Tool | What it returns |
|---|---|
| `search` | traders and coins by name, handle, @x, $ticker or address |
| `get_trader` | a trader's profile: pnl 30d, roi, win rate, fair play verdict, open positions, latest trades and theses |
| `get_leaderboard` | traders ranked over 1d, 7d or 30d by pnl, realized, roi, win rate or copiers |
| `get_token` | a coin: price, market cap, liquidity, which tracked traders hold or sold it, their theses |
| `get_theses` | the latest or most popular theses posted by tracked traders |
| `get_hot_coins` | coins tracked traders are buying now, over 1h or 24h |
| `get_live_trades` | the live tape of buys and sells, newest first, with a cursor; `traders` follows a watchlist of up to 25 handles in one call |
| `get_alerts` | confluence, big trade and thesis events since a cursor, with your thresholds |
| `get_hot_index` | coins ranked 0-100 by attention right now |
| `get_money_flow` | coins ranked by dollars bought or sold by tracked traders |
| `get_dex_paid` | coins whose team paid for a dexscreener profile in the last 24 h |
| `hl_get_traders` | hyperliquid perp traders ranked by pnl or roi |
| `hl_get_trader` | one hyperliquid trader: metrics, open positions, latest fills |
| `hl_get_markets` | live hyperliquid markets: price, volume, open interest, funding |
| `hl_get_market_read` | a read of one major market: technicals, funding, positioning of top traders |
| `hl_get_calls` | x analysts ranked by the track record of their calls on one market |

With a free api key, alert webhooks on top:

| Tool | What it returns |
|---|---|
| `create_alert_webhook` | push alerts to your https url, signed |
| `list_alert_webhooks` | your webhooks and their delivery state |
| `delete_alert_webhook` | stop and delete one webhook |

The server describes every tool and its parameters itself: call `tools/list`.

## Alerts

**By polling, no key.** Call `get_alerts`, keep the `cursor` it returns, and pass it back as `since` a minute later. See [`examples/alerts-poll.mjs`](examples/alerts-poll.mjs).

**Following a watchlist.** Call `get_live_trades` with `traders` (handles) and the previous `cursor` as `since`, once a minute: every new trade of those traders in one call (REST: `/v1/trades?traders=handle1,handle2&since=CURSOR`). Reading each profile in a loop hits the heavier rate limit.

**By webhook, with a key.** `create_alert_webhook` registers your https url and returns a signing secret, shown once. New alerts are posted about once a minute. Each delivery carries the header `x-copytop-signature: sha256=<hmac-sha256(secret, raw body)>`. Answer 2xx within 5 seconds. See [`examples/webhook-receiver.mjs`](examples/webhook-receiver.mjs).

An alert looks like this:

```json
{
  "kind": "confluence",
  "at": "2026-11-14T21:22:17.065Z",
  "chain": "solana",
  "token": "<mint address>",
  "symbol": "CATE",
  "topTraders": 3,
  "traders": 9,
  "mcap": 15747975,
  "boughtUsd": 7618,
  "soldUsd": 0,
  "url": "https://copy.top/token/solana/<mint address>"
}
```

## Examples

- [`examples/curl.sh`](examples/curl.sh): raw JSON-RPC calls
- [`examples/alerts-poll.mjs`](examples/alerts-poll.mjs): an alert loop in 30 lines, no dependency
- [`examples/webhook-receiver.mjs`](examples/webhook-receiver.mjs): receive webhooks and check the signature

## Api keys

Sign in on [copy.top](https://copy.top), open your account page and create a key under "api keys". It is free. The key is shown once, you can hold three, and you can revoke any of them at any time.

## Limits

| | Calls a minute | Tools |
|---|---|---|
| Without a key | 20 per ip | 16 |
| With a key | 60 | 19 |

Search and single trader or coin lookups have a lower limit without a key. A call over the limit gets HTTP 429: wait and retry.

## Good to know

- Figures are data, not advice. Most traders lose money, and a trader's past results do not predict future results.
- copy.top is independent. It is not affiliated with, endorsed by or operated by fomo, pump.fun or hyperliquid.
- Questions: [@copytop_ on x](https://x.com/copytop_).
