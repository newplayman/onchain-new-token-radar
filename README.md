# On-chain New-Token Radar / 链上新币雷达

A single-file Python script that watches newly listed tokens on DEX Screener and alerts you when one passes three simple filters: liquidity, 24h volume and pair age. Standard library only, free public API, optional Telegram alerts.

一个单文件 Python 脚本：盯着 DEX Screener 上新出现的代币，满足流动性、24 小时成交量、交易对年龄三个条件时提醒你。只用 Python 标准库，免费公开 API，可选 Telegram 推送。

> **Risk warning / 风险提示:** This is a monitoring tool, **not a trading signal** and **not financial advice**. Passing the filter only means a token is alive, not that it is a good trade. Scams and rug pulls are common, and liquidity can be pulled minutes after an alert. Use at your own risk.
>
> 这是监控工具，**不是交易信号**，**不构成任何投资建议**。通过筛选只说明这个币"还活着"，不代表值得买。骗局和撤池子很常见，提醒发出几分钟后流动性就可能被撤走。风险自负。

---

## English

### What it does

Every `INTERVAL_SEC` seconds (default 120) the radar:

1. Pulls the latest token profiles from `https://api.dexscreener.com/token-profiles/latest/v1`.
2. Keeps tokens on the chains you choose (default `solana,base`).
3. Looks up their trading pairs (30 tokens per request) and keeps the most liquid pair for each token.
4. Alerts once per token when the pair passes all three filters:
   - Liquidity ≥ `MIN_LIQ_USD` (default $20,000)
   - 24h volume ≥ `MIN_VOL_H24` (default $50,000)
   - Pair age ≤ `MAX_AGE_HOURS` (default 72 hours)

API errors are printed and the loop keeps running.

### Install and run

Requires Python 3.8+. No packages to install.

```bash
git clone https://github.com/newplayman/onchain-new-token-radar.git
cd onchain-new-token-radar
python3 radar.py
```

Without Telegram settings, alerts are printed to the terminal. Stop with `Ctrl+C`.

### Tune the three filters

All settings are environment variables, so you never need to edit the code:

| Variable | Default | Meaning |
|---|---|---|
| `CHAINS` | `solana,base` | Comma-separated DEX Screener chain ids, e.g. `solana,base,bsc,ethereum` |
| `MIN_LIQ_USD` | `20000` | Minimum pool liquidity in USD |
| `MIN_VOL_H24` | `50000` | Minimum 24h trading volume in USD |
| `MAX_AGE_HOURS` | `72` | Maximum age of the trading pair in hours |
| `INTERVAL_SEC` | `120` | Seconds between checks |

Example, stricter filters on Solana only, checking every minute:

```bash
CHAINS=solana MIN_LIQ_USD=50000 MIN_VOL_H24=200000 MAX_AGE_HOURS=24 INTERVAL_SEC=60 python3 radar.py
```

Higher liquidity and volume mean fewer, more active tokens. A lower max age means only very fresh pairs. Keep `INTERVAL_SEC` at 60 or more to stay well within the public API's rate limits.

### Send alerts to Telegram

1. In Telegram, message **@BotFather**, send `/newbot` and follow the steps. Copy the bot token it gives you.
2. Send any message to your new bot, then open `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` in a browser and copy `chat.id` from the result.
3. Run:

```bash
export TG_BOT_TOKEN="your-bot-token"
export TG_CHAT_ID="your-chat-id"
python3 radar.py
```

Keep your bot token private. Don't commit it; `.env` is already in `.gitignore`.

### Run it in the background

```bash
nohup python3 radar.py > radar.log 2>&1 &
```

Note: the "already alerted" list lives in memory, so after a restart a token that still passes may alert again.

### Extend it with a coding agent

Every change is one plain-English prompt, for example:

- "Add the 1-hour price change and skip anything down more than 50%."
- "Write every alert to a CSV so I can review them next week."

---

## 中文

### 它做什么

每隔 `INTERVAL_SEC` 秒（默认 120 秒），雷达会：

1. 从 `https://api.dexscreener.com/token-profiles/latest/v1` 拉取最新的代币资料。
2. 只保留你指定的链（默认 `solana,base`）。
3. 查询这些代币的交易对（每次请求 30 个），每个代币只保留流动性最高的那个池子。
4. 当交易对同时满足三个条件时，对每个代币只提醒一次：
   - 流动性 ≥ `MIN_LIQ_USD`（默认 2 万美元）
   - 24 小时成交量 ≥ `MIN_VOL_H24`（默认 5 万美元）
   - 交易对年龄 ≤ `MAX_AGE_HOURS`（默认 72 小时）

API 出错时只打印错误，循环继续跑。

### 安装和运行

需要 Python 3.8 及以上，不用装任何第三方包。

```bash
git clone https://github.com/newplayman/onchain-new-token-radar.git
cd onchain-new-token-radar
python3 radar.py
```

没有配置 Telegram 时，提醒直接打印在终端里。按 `Ctrl+C` 停止。

### 调整三个筛选条件

所有设置都是环境变量，不用改代码：

| 变量 | 默认值 | 含义 |
|---|---|---|
| `CHAINS` | `solana,base` | 用逗号分隔的 DEX Screener 链名，比如 `solana,base,bsc,ethereum` |
| `MIN_LIQ_USD` | `20000` | 池子最低流动性（美元） |
| `MIN_VOL_H24` | `50000` | 24 小时最低成交量（美元） |
| `MAX_AGE_HOURS` | `72` | 交易对最大年龄（小时） |
| `INTERVAL_SEC` | `120` | 每次检查间隔（秒） |

例子：只看 Solana、条件更严、每分钟查一次：

```bash
CHAINS=solana MIN_LIQ_USD=50000 MIN_VOL_H24=200000 MAX_AGE_HOURS=24 INTERVAL_SEC=60 python3 radar.py
```

流动性和成交量调高，提醒更少、更活跃；最大年龄调低，只看刚上的新池子。`INTERVAL_SEC` 建议不低于 60，避免触发公开 API 的频率限制。

### 接入 Telegram 推送

1. 在 Telegram 里找 **@BotFather**，发送 `/newbot`，按提示创建机器人，复制它给你的 bot token。
2. 给你的新机器人随便发一条消息，然后在浏览器打开 `https://api.telegram.org/bot<你的TOKEN>/getUpdates`，从结果里复制 `chat.id`。
3. 运行：

```bash
export TG_BOT_TOKEN="你的 bot token"
export TG_CHAT_ID="你的 chat id"
python3 radar.py
```

bot token 不要外泄，也不要提交到仓库；`.env` 已经写进 `.gitignore`。

### 后台运行

```bash
nohup python3 radar.py > radar.log 2>&1 &
```

注意："已提醒过"的记录只存在内存里，重启后仍满足条件的币可能会再提醒一次。

### 用编程 Agent 扩展

每个改动一句话就够，比如：

- "加上 1 小时涨跌幅，跌超 50% 的跳过。"
- "把每条提醒写进 CSV，方便下周复盘。"

---

## License / 许可

MIT, see [LICENSE](LICENSE).
