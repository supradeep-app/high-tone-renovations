# High Tone Renovations website on Cloudflare

This folder is the whole website, ready for Cloudflare. One Cloudflare Worker serves the pages and runs the AI chat assistant. Every key stays on Cloudflare's servers and never appears in the page.

What's here:

| File | What it does |
|---|---|
| `public/index.html` | The website, with the chat button built in |
| `public/logo-white.png` | The logo |
| `public/_headers` | Basic security headers |
| `src/index.js` | The server code for the AI chat (Claude now, ChatGPT can be switched on later) |
| `wrangler.jsonc` | Cloudflare settings, including the chat rate limit (8 messages a minute per visitor) |
| `package.json` | Tells Cloudflare which tools to install |

You don't need to edit any code. Every key goes into the Cloudflare dashboard.

---

## Your steps, in order

Allow about 30 minutes in total. Do them one at a time.

### Step 1. Put the code on GitHub
Claude can do this for you once GitHub is connected. If you'd rather do it yourself:
1. On github.com, click **New repository**, name it `high-tone-renovations`, choose **Private**, and click **Create repository**.
2. Click **uploading an existing file**, drag in everything in this folder (including the `public` and `src` folders), then click **Commit changes**.

### Step 2. Connect GitHub to Cloudflare (this deploys the site)
1. In the Cloudflare dashboard, open **Workers & Pages** and click **Create**.
2. Choose **Import a repository**, then sign in to GitHub and allow access to the `high-tone-renovations` repo.
3. Pick the repo. Leave the build settings as they are (the deploy command is `npx wrangler deploy`), then click **Deploy**.
4. After a minute you'll get a link ending in `.workers.dev`. The site works there already. The chat button stays hidden until Steps 3 to 5 are done.

From then on, every change pushed to GitHub goes live automatically.

> The `.workers.dev` link is public. Don't share it until the placeholder license number, phone, address and reviews are replaced (Step 7).

### Step 3. Turn on the bot check (Turnstile, free)
1. In the Cloudflare dashboard, open **Turnstile** and click **Add widget**.
2. Name it `High Tone site`. Under hostnames, add the `.workers.dev` address from Step 2 (and your real domain later).
3. Widget mode: **Managed**. Click **Create**.
4. Keep the page open. You'll copy the **Site key** and the **Secret key** in Step 5.

### Step 4. Get a Claude API key and set a spend cap
1. Go to **platform.claude.com** and sign in or sign up. This is separate from your claude.ai login.
2. Under **Billing**, add a card and buy a small amount of credit (for example $10).
3. Under **Limits**, set a monthly spend limit (for example $10). This is your hard cap.
4. Under **API keys**, click **Create key**, name it `high-tone-website`, and copy it. It's shown only once.

### Step 5. Add the keys to Cloudflare
1. In **Workers & Pages**, open `high-tone-renovations`, then **Settings**, then **Variables and Secrets**.
2. Click **Add**, choose type **Secret**, and add each of these one at a time:

| Name | Value |
|---|---|
| `ANTHROPIC_API_KEY` | the key from Step 4 |
| `TURNSTILE_SECRET` | Turnstile **Secret key** from Step 3 |
| `TURNSTILE_SITE_KEY` | Turnstile **Site key** from Step 3 |
| `WEB3FORMS_KEY` | your key from Step 6 (add it once you have it) |

3. Click **Deploy** to save. Refresh the site and the **Ask about your project** button appears in the bottom right corner.

### Step 6. Turn on the estimate form (Web3Forms, free)
1. Go to **web3forms.com**, enter the email address where estimate requests should arrive, and click **Create Access Key**.
2. Copy the key from the email and add it as `WEB3FORMS_KEY` in Step 5.

### Step 7. Replace placeholders (before sharing the link)
Send Claude the real license number, phone, address, service area, reviews and photos. Claude updates the site and pushes it, and it redeploys on its own.

### Step 8. Connect the domain
1. Buy the domain in the client's name. Cloudflare sells domains at cost under **Domain Registration**, about $10 to $15 a year for a `.com`.
2. Open the Worker, then **Settings**, then **Domains & Routes**. Click **Add**, then **Custom domain**, and enter the domain (for example `hightonerenovations.com`). Add `www.` the same way.
3. Add the domain to the Turnstile widget's hostnames (Step 3).

---

## Options for later

- **Cheaper AI model:** add a text variable `AI_MODEL` = `claude-haiku-5-5`. The default is `claude-opus-5-5`, Anthropic's current main model. Haiku 5.5 costs about 1/40th as much per message and is usually fine for simple Q&A.
- **Use ChatGPT instead:** add the secret `OPENAI_API_KEY`, then set `AI_PROVIDER` = `openai` and `AI_MODEL` = an OpenAI model name.
- **Tighter rate limit:** change `limit` in `wrangler.jsonc`.
- **Extra protection:** in the Cloudflare dashboard, go to **Security**, then **WAF**, then **Rate limiting rules**. Add one rule for the URI path `/api/chat`. The free plan includes one rule.

## Costs (passed through to the client at cost)
- Cloudflare Workers, Turnstile and SSL: free on the free plan (100,000 requests a day)
- Domain: about $10 to $15 a year
- Claude API: pay per use, capped by the spend limit in Step 4
- Web3Forms: free (250 submissions a month)
