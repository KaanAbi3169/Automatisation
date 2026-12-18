# Tool-, Agenten- und Automations-Stack für ein Faceless-KI-Business (Stand: Dez. 2026)

Research date: 2026-12-17. Most third-party pricing figures conflict across sources; vendor pages should be re-checked before purchase. USD unless noted. EUR ≈ USD × 0.92 is only a rough planning conversion (not sourced).

## 1. Orchestration / Automation platforms and agent frameworks

### Takeaway
n8n (self-hosted Community Edition = free, unlimited executions, only VPS cost) is the cheapest and most flexible backbone; Make is the cheapest no-code SaaS; Zapier is easiest but expensive per task. Agent frameworks (Claude Agent SDK, OpenAI Agents SDK, LangGraph, CrewAI) are free libraries – cost comes from model tokens.

### Cited Findings
- n8n Cloud Starter ≈ $24/mo (monthly) or ~$20/mo annual for 2,500 executions; Pro ≈ $60/mo (monthly) / $50 annual for 10,000 executions; prices are published in EUR; sources disagree on exact figures — [Dupple n8n pricing 2026](https://dupple.com/learn/n8n-pricing); [Jetadmin, Sept 2026](https://www.jetadmin.io/blog/n8n-pricing/); official: [n8n.io/plans](https://n8n.io/plans)
- n8n self-hosted Community Edition: free, unlimited executions; hosting ~$3–7/mo on a small VPS up to ~$50–200/mo at volume; Business (self-hosted) €800/mo or €667/mo annual for 40,000 executions — [Dupple](https://dupple.com/learn/n8n-pricing); [CloudZero](https://www.cloudzero.com/blog/n8n-pricing/)
- Security: a remote-code-execution vulnerability disclosed in 2026 affected unpatched self-hosted n8n instances → self-hosters must patch promptly — [Dupple](https://dupple.com/learn/n8n-pricing)
- Zapier Starter ~$19.99/mo (annual) for 750 tasks and 20 Zaps; extra tasks $0.01–0.03 — [DEV: Zapier vs Make 2026](https://dev.to/trackstack/zapier-vs-make-in-2026-the-honest-cost-feature-breakdown-gp3); [Firecrawl, checked Oct 12 2026](https://www.firecrawl.dev/alexandria/alternatives/zapier)
- Make Core: quoted as $9/mo for 10,000 ops in many pages, but one source says that figure is outdated (~$10.59/mo); extra credits ~$10 per 1,000 — [automationatlas](https://automationatlas.io/answers/make-pricing-vs-zapier-cost/); [aicomparison.ai](https://aicomparison.ai/make-alternatives/)
- Activepieces: free/self-hostable Community Edition; paid ~$20–25/mo (Plus $25 + ~$1/1,000 tasks); ~280+ integrations vs Make 3,000+ and Zapier 8,000+ — [costbench](https://costbench.com/compare/activepieces-vs-make/); [Activepieces blog](https://www.activepieces.com/blog/automation-pricing)
- Pipedream: developer-focused, billed by compute credits per second, paid from ~$29/mo, generous free tier — [DEV: best Zapier alternatives](https://dev.to/devtoolpicks/best-zapier-alternatives-for-solo-developers-in-2026-339k)
- Agent frameworks: LangGraph library MIT (LangGraph Platform: free self-host up to ~100K node executions/mo, Plus $39/user/mo + usage, July 2026); CrewAI OSS free, managed Basic 50 executions/mo then Enterprise custom; OpenAI Agents SDK free (pay tokens); Claude Agent SDK free SDK, pay tokens — [Rework comparison](https://resources.rework.com/tools/ai-data-infra/langgraph-vs-crewai-vs-openai-agents-sdk); [requesty.ai](https://requesty.ai/blog/best-ai-agent-sdks-compared-2026-langchain-crewai-openai-anthropic-google)
- Single vendor-authored benchmark (orchestrator + 3 workers, Claude Opus 4.7): ~18,500 tokens LangGraph, ~22,000 Claude Agent SDK, ~41,000 CrewAI — [pasqualepillitteri.it](https://pasqualepillitteri.it/en/news/3095/claude-agent-sdk-vs-langgraph-vs-crewai-benchmark-2026-en)
- Claude Managed Agents (hosted agent runtime): tokens at model rates + $0.08 per session-hour runtime — [Anthropic pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)
- Claude consumer plans: Pro $20/mo ($17 annual), Max $100/mo (includes $100/mo API credits), Ultra $200/mo (includes $200 API credits) — [claude.com/pricing](https://claude.com/pricing)
- Example open-source reference: collij22/yt-faceless-automation = Claude Code subagents (research-analyst, scriptwriter, asset-curator, voiceover-producer, video-assembler, uploader, optimizer, revenue-analyst) + MCP servers (Firecrawl, n8n MCP, Ref) + n8n YouTube node + Python/FFmpeg assembly; no explicit approval gate before upload; no license shown — [GitHub](https://github.com/collij22/yt-faceless-automation)

### MCP servers / connectors relevant for content & social
- Blotato markets itself as "a social media API built for AI agents like ChatGPT and Claude"; Metricool MCP works on Starter, its API needs Advanced; Publer MCP in beta/limited Enterprise cohort — [Blotato research, checked 7 Oct 2026](https://www.blotato.com/research/social-media-agent-pricing); [upload-post.com scheduler comparison](https://www.upload-post.com/best-social-media-schedulers/)
- n8n MCP and Firecrawl MCP used in faceless pipeline — [GitHub yt-faceless-automation](https://github.com/collij22/yt-faceless-automation)

### Inferences
- Observed in this Claude environment (not a web source): ready-made MCP connectors exist for Buffer (posts/ideas/metrics), Metricool (scheduling, best time to post, analytics), vidIQ (keyword research, outliers, trends, title/thumbnail scoring, video generation, YouTube metadata updates, social publishing), ElevenLabs (TTS, voice design, image/video), Higgsfield (image/video/audio generation, TikTok publishing, editing room, virality predictor), Canva (designs/thumbnails/export), Windsor.ai (YouTube/TikTok/IG/FB/LinkedIn/Threads upload + analytics), Google Drive. This means a Claude Code/Cowork agent can drive almost the whole pipeline via MCP without writing custom API code.
- Recommended default: n8n self-hosted on a €5–10 VPS for scheduled/deterministic flows + Claude Agent SDK/Claude Code for "judgment" steps (ideation, scripting, QA). Make as no-code fallback.

### Gaps
- Official n8n/Make/Zapier pricing pages not fetched directly; figures from secondary blogs.
- No reliable data on Claude Agent SDK billing split (one June 2026 report) — unverified.

## 2. LLMs and API costs; cost per 1,000 articles/scripts

### Takeaway
Text generation is now a negligible cost: 1,000 long scripts cost roughly $2 (Haiku 5.5) to ~$30 (Sonnet 5.5) to ~$65 (Opus 5.5), halved via Batch API. Media (video/voice) dominates budget.

### Cited Findings (official Anthropic, fetched 2026-12-17)
- Claude Opus 5.5: $4 in / $20 out per MTok; Sonnet 5.5: $2 / $10; Sonnet 5: $2 / $10 (introductory price made permanent; planned increase to $3/$15 cancelled); Haiku 5.5: $0.10 / $0.50 (prompts ≤100k tokens), $0.50 / $2.50 above; Haiku 4.5 $1/$5; Fable 5.2 $8/$40 — [Anthropic pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)
- Batch API: −50% on input and output; cache hits 0.05x on Opus/Sonnet 5.5, 0.1x on most others; discounts stack — [Anthropic pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)
- Claude 4.7+ tokenizer produces ~30% more tokens for the same text — [Anthropic pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)
- Web search tool $10 per 1,000 searches; web fetch free beyond tokens; no free API tier, min. purchase $5 — [Anthropic pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)
- OpenAI / Google (secondary, conflicting): GPT-5.6 Luna listed at $1 in / $6 out; GPT-5 Mini $0.25/$2; Gemini 3.6 Flash $1.50/$7.50; Gemini 3.1 Pro $2/$12 — [dev.to May 2026 table](https://dev.to/owen_fox/ai-api-pricing-comparison-may-2026-every-major-model-in-one-table-112g); [fourweekmba](https://fourweekmba.com/ai-token-prices/) (unverified vs official pages)

### Inferences (own calculation)
- Assumption: 1 script/article ≈ 3,000 input tokens (prompt + research context) + ~2,600 output tokens (~1,500 words with new tokenizer).
  - Haiku 5.5: 1,000 × (3,000×$0.10 + 2,600×$0.50)/1M ≈ **$1.60** (batch ≈ $0.80)
  - Sonnet 5.5: ≈ $6 + $26 = **$32** (batch ≈ $16)
  - Opus 5.5: ≈ $12 + $52 = **$64** (batch ≈ $32)
  - Adding a research step with 5 web searches per script adds $0.05/script = $50 per 1,000.
- Practical pattern: Opus/Sonnet for ideation & final script, Haiku for metadata/tags/descriptions/translations; batch API for nightly bulk runs.
- Open models (Llama/Qwen etc. via local Ollama) can bring text cost to ~0 but need GPU/VPS; not researched in detail (gap).

### Gaps
- Official OpenAI and Google pricing pages not fetched; open-model hosting costs not researched.

## 3. Media generation (voice, video, avatars, images, music, editing, thumbnails)

### Takeaway
Voice ≈ $22–99/mo (ElevenLabs Creator/Pro). AI video is the main variable cost: $0.02–0.40 per second via API (Veo 3.1 Lite $0.05/s → 60s ≈ $3). Sora 2 API was shut down 24 Sept 2026. Suno music licensing is in transition (WMG deal; licensed models in 2026; UMG/Sony disputes reported open early 2026).

### Cited Findings – Voice
- ElevenLabs: Starter $5–6, Creator $22/mo (~$18 annual; 100k characters, commercial rights, Professional Voice Cloning), Pro $99/mo (~500k chars), Scale $299–330, Business $990; one source says Creator rose from $11 to $22 in early 2026 — [DEV ElevenLabs pricing 2026](https://dev.to/techsifted/elevenlabs-pricing-2026-plans-credits-and-api-costs-explained-1549); [eesel.ai](https://eesel.ai/blog/elevenlabs-pricing); [bigvu](https://bigvu.tv/blog/elevenlabs-pricing-2026-plans-credits-commercial-rights-api-costs/)

### Cited Findings – Video (official per-second API rates compiled Aug 2026)
- Veo 3.1: $0.40/s (720p–1080p, audio included), $0.60/s 4K; Veo 3.1 Fast $0.10/s 720p, $0.12/s 1080p; Veo 3.1 Lite $0.05/s 720p, $0.08/s 1080p — [invideo price index Aug 2026](https://invideo.io/blog/ai-video-model-pricing)
- Sora 2: $0.10/s (sora-2 720p) to $0.70/s (sora-2-pro 1080p); **Sora 2 API sunset 24 Sept 2026, no replacement** — [invideo](https://invideo.io/blog/ai-video-model-pricing); [DEV/skila.ai](https://dev.to/skilaai/google-just-made-ai-video-50-cheaper-openai-killed-sora-heres-the-new-pricing-math-1ag4)
- Kling 3.0 Turbo ¥0.8/s (~$0.11) 720p official; on fal.ai Kling 3.0 halved from $0.224 to $0.112/s (Feb–Mar 2026) — [invideo](https://invideo.io/blog/ai-video-model-pricing); [modelslab](https://modelslab.com/blog/veo-3-1-vs-kling-3-0-vs-sora-2-ai-video-api-pricing-2026/)
- MiniMax-H3 $0.13/s at 2K (launched 31 July 2026); Grok Imagine Video $0.05–0.08/s; LTX-2.3 Fast $0.06–0.24/s; Pruna P-Video $0.02/s 720p; Seedance ~¥1 (~$0.14)/s approx., Seedance Mini ~$0.022/s approx. — [invideo](https://invideo.io/blog/ai-video-model-pricing)
- Runway subscription: Standard $12–15, Pro $28, Unlimited $76 (sources conflict) — [costbench HeyGen vs Runway](https://www.costbench.com/compare/heygen-vs-runway/); [argil.ai](https://argil.ai/blog/runway-pricing-plans-5c7fc)
- Avatars: HeyGen Creator ~$29/mo; legacy unlimited plans discontinued after 15 May 2026; Synthesia Starter $19–22, Pro $89 — [eesel HeyGen](https://eesel.ai/blog/heygen-pricing); [arcade.software comparison](https://www.arcade.software/post/ai-video-pricing-comparison-2026)

### Cited Findings – Images / thumbnails
- Midjourney $10–120/mo; Ideogram Plus ~$15–20/mo (estimate) — [eesel Midjourney](https://eesel.ai/blog/midjourney-pricing); [magichour image pricing](https://magichour.ai/blog/cost-of-ai-image-generators)

### Cited Findings – Music
- WMG settled with Suno (25 Nov 2025) + licensing deal; Suno to launch licensed models in 2026 and deprecate current models; downloads require paid account; WMG artists opt-in — [Billboard](https://billboard.com/pro/suno-warner-music-sign-ai-licensing-deal-settle-lawsuit/); [Music Business Worldwide](https://www.musicbusinessworldwide.com/warner-music-group-settles-with-suno/)
- Early-2026 reporting: Universal and Sony disputes with Suno continuing; new actions in Europe — [Rolling Stone](https://www.rollingstone.com/music/music-features/suno-warner-music-group-AI-music-settlement-lawsuit-1235472868/) (per search summary)

### Cited Findings – Editing / clipping
- Opus Clip: Starter $15, Pro $29 (other source: $19/$39/$99) — [castmagic](https://www.castmagic.io/blog/opus-clip-pricing); [ssemble](https://www.ssemble.com/blog/best-ai-clipping-tools-2026)
- Submagic from $12/mo (yearly) / $16 Starter (10 videos) — [ssemble](https://www.ssemble.com/blog/best-ai-clipping-tools-2026)
- CapCut Pro $19.99/mo or $179.99/yr; free plan exists — [hackceleration](https://hackceleration.com/labs/best/video-editing-software-content-creators)

### Inferences
- Cost per 60-s Short (video only): stock B-roll + FFmpeg ≈ $0; Veo 3.1 Lite 720p ≈ $3; Veo 3.1 Fast ≈ $6; Veo 3.1 full ≈ $24; Kling ≈ $6.7. For long-form (8–10 min) full AI video is uneconomic → use stock/AI stills + Ken-Burns + a few AI hero shots.
- Music: safest is royalty-free libraries or platform audio libraries; Suno only on paid plan and with awareness of unresolved UMG/Sony status.

### Gaps
- Udio status 2026, Midjourney API availability, GPT-image / Flux / Ideogram API per-image prices, Descript and Higgsfield plan prices not verified.

## 4. Research / SEO tools

### Takeaway
vidIQ (~$7.50–79/mo, now also offers MCP with keyword research, outliers, trends, generation) and TubeBuddy (~$9/mo) cover YouTube SEO; pricing structures were restructured in 2026 and conflict between sources.

### Cited Findings
- vidIQ: Pro $7.50 · Boost $39 · Boost+ $79 per one source; another says Pro folded into Boost/Max lineup; Boost $39/mo ($16.58 annual) — [ssemble](https://www.ssemble.com/blog/best-ai-clipping-tools-2026); [Rework best AI tools for YouTube 2026](https://resources.rework.com/tools/ai-tools/best-ai-tools-for-youtube-2026); [Capterra](https://www.capterra.com/p/182133/vidIQ/pricing/)
- TubeBuddy ~$9/mo — [vidIQ vs TubeBuddy](https://vidiq.com/pt/compare/vidiq-vs-tubebuddy/)
- Faceless pipeline research sources used in reference repo: TubeBuddy, Exploding Topics, Firecrawl scraping, Brave Search API — [GitHub yt-faceless-automation](https://github.com/collij22/yt-faceless-automation)

### Gaps
- Ahrefs/Semrush alternatives, Exploding Topics, Glimpse, Google Trends API pricing not researched (tool budget).

## 5. Publishing / scheduling and official platform APIs (approvals)

### Takeaway
Use a scheduler (Blotato $29 flat, Buffer, Metricool, Publer) or their MCP/API instead of building direct API integrations: direct APIs require audits/app review (TikTok audit to post publicly, YouTube 10,000 units/day default, Meta App Review + Business Verification).

### Cited Findings
- Blotato $29/mo flat, up to 20 accounts, 9 platforms; Metricool $35 (HTTP API at $67–77 tier); Buffer $54 (Blotato's comparison, 7 Oct 2026; vendor-authored); Buffer per channel: Free 3 channels/10 posts, Essentials $5/channel, Team $10/channel — [Blotato research](https://www.blotato.com/research/social-media-agent-pricing); [Blotato Buffer pricing](https://www.blotato.com/blog/buffer-pricing)
- Publer REST API on Business+; MCP beta — [upload-post.com](https://www.upload-post.com/best-social-media-schedulers/)
- TikTok Content Posting API: unaudited clients → all posts private (SELF_ONLY); max 5 users posting per 24h; error `unaudited_client_can_only_post_to_private_accounts`; audit required to lift; app review takes several days–2 weeks — [TikTok Direct Post reference](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post); [TikTok Content Sharing Guidelines](https://developers.tiktok.com/doc/content-sharing-guidelines); [TikTok getting-started FAQ](https://developers.tiktok.com/doc/getting-started-faq)
- YouTube Data API: default 10,000 units/day/project; videos.insert listed at 100 units in some versions of the cost page vs 1,600 in others (conflict; 1,600 = ~6 uploads/day by default); more quota requires a compliance audit — [YouTube quota cost](https://developers.google.com/youtube/v3/determine_quota_cost); [Quota and Compliance Audits](https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits?hl=en)
- Instagram: 50 API-published posts per rolling 24h per account (docs also show 100 in one section; older 25); `instagram_content_publish` / `instagram_business_content_publish` need App Review for Advanced Access + Business Verification (App Review page updated 30 June 2026) — [IG content_publishing_limit](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit); [IG Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/); [IG App Review](https://developers.facebook.com/docs/instagram-platform/app-review)

### Inferences
- For a solo operator, a scheduler that already passed TikTok audit/Meta review (Blotato, Buffer, Metricool, Upload-Post) is the fastest legal path; own API app only makes sense at scale.

### Gaps
- Unconfirmed whether YouTube upload cost is currently 100 or 1,600 units (English page not fetched).

## 6. Sales / monetization infrastructure

### Takeaway
For an EU seller of digital products, a Merchant of Record (Paddle, Stripe Managed Payments, Gumroad) handles VAT; Lemon Squeezy is being wound down (stops payments 31 Mar 2027).

### Cited Findings
- Lemon Squeezy: closed new store sign-ups 16 Nov 2026, stops processing 31 Mar 2027; successor = Stripe Managed Payments; fee 5% + $0.50 (+1.5% international per one source) — [beancount.io, Nov 22 2026](https://beancount.io/blog/2026/11/22/paddle-vs-lemon-squeezy-vs-gumroad-merchant-of-record-guide); [Rework LS alternatives](https://resources.rework.com/tools/billing-revenue/best-lemon-squeezy-alternatives)
- Stripe Managed Payments: +3.5% on top of standard Stripe fees (2.9% + fixed); digital products only; still preview/restricted — [dev.to fee comparison 2026](https://dev.to/jettfu/stripe-vs-paddle-vs-lemon-squeezy-fee-comparison-2026-2c77); [globalsolo](https://www.globalsolo.global/blog/stripe-vs-paddle-vs-lemon-squeezy-2026)
- Paddle 5% + $0.50, collects/remits tax in 200+ jurisdictions; Gumroad MoR since 1 Jan 2025; $20 US sale fees: Gumroad $3.38 vs LS/Paddle $1.50 vs Stripe MP $1.58 (checked 8 Nov 2026) — [beancount.io](https://beancount.io/blog/2026/11/22/paddle-vs-lemon-squeezy-vs-gumroad-merchant-of-record-guide)
- Dispute handling claims for MoRs were corrected in one article — verify per provider — [beancount.io](https://beancount.io/blog/2026/11/22/paddle-vs-lemon-squeezy-vs-gumroad-merchant-of-record-guide)

### Gaps
- Shopify, Printful/Printify, Beehiiv, Systeme.io, WordPress hosting prices not researched in this pass (tool budget).

## 7. Reference pipelines, monthly cost estimates, human-in-the-loop & policy

### Takeaway
A full trend → script → voice → video → upload → analytics loop is buildable with off-the-shelf n8n templates or open-source repos for ~€50–150/mo (small) to ~€400–1,000/mo (medium). The binding constraint is not tech but platform policy: YouTube demonetizes mass-produced/repetitive content channel-wide, and the EU AI Act Art. 50 requires labelling of realistic AI content since 2 Aug 2026.

### Cited Findings – pipelines
- Open-source/templated pipelines: nils44344/FreeFaceless (self-hosted, Pexels B-roll, FFmpeg); gyoridavid/short-video-maker (text→short video, connectable to n8n); n8n templates 11589 (POV video → YouTube), 20025 (OpenAI + Orshot), 19628 (Zvid + ElevenLabs + OpenRouter); GitLab project using GitHub Actions + FFmpeg + Unsplash to post to YT/TikTok/IG — [DEV FreeFaceless](https://dev.to/nils44344/how-i-built-a-free-self-hosted-pipeline-that-auto-generates-faceless-youtube-shorts-3je4); [n8n workflow 11589](https://n8n.io/workflows/11589-automated-pov-video-creation-with-ai-scripts-visual-generation-and-youtube/); [n8n workflow 19628](https://n8n.io/workflows/19628-create-faceless-youtube-shorts-with-zvid-elevenlabs-and-openrouter/); [GitLab video-automation topic](https://gitlab.com/explore/projects/topics/video-automation)
- yt-faceless-automation 8 phases: research/niche → script+SEO with policy guardrails → assets+TTS → FFmpeg assembly → n8n upload → analytics/A-B → monetization — [GitHub](https://github.com/collij22/yt-faceless-automation)

### Cited Findings – policy / compliance
- YouTube July 2026 clarification of "inauthentic content": non-monetizable = generic/repetitive, unsatisfying/off-putting, AI personas on sensitive topics (health, finance); demonetization can apply to the entire channel; AI tools for scripting/editing alone don't disqualify — [TechCrunch 20 Jul 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/); [Tubefilter 13 Jul 2026](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/); [YouTube YPP policy](https://support.google.com/youtube/answer/1311392)
- EU AI Act Art. 50 in force 2 Aug 2026: deployers must visibly label realistic deepfakes; providers must machine-mark outputs (grace to 2 Dec 2026 for providers only, not publishers); voluntary EU icons — [Orrick Aug 2026](https://www.orrick.com/en/Insights/2026/08/EU-AI-Act-Transparency-Obligations-for-AI-Generated-Content-Article-50); [Notebookcheck](https://www.notebookcheck.net/EU-AI-Act-creators-get-no-grace-period-for-labeling-AI-content.1358267.0.html); [DLA Piper](https://www.dlapiper.com/insights/publications/2026/08/the-eus-new-guidelines-on-ai-transparency)
- TikTok: >3 billion videos tagged via creator disclosures, detection, Content Credentials — [TheNextWeb 31 Jul 2026](https://thenextweb.com/news/eu-ai-act-labels-compulsory-synthetic-content)

### Inferences – example budgets (own estimates from cited unit prices)
- **Small (1 channel, 1 Short/day + 2 long-form/week, stock+AI stills):** n8n VPS ~$7; Claude API ~$5–15; ElevenLabs Creator $22; AI video hero shots (Veo Lite ~10 s/day) ~$15; Blotato $29; vidIQ Boost ~$17–39; CapCut/Submagic optional $12–20 → **≈ $100–150/mo (~€90–140)**.
- **Medium (3–5 channels/languages, 3 Shorts/day each, more AI video):** n8n VPS/Pro $20–60; Claude API $30–80; ElevenLabs Pro $99; AI video ~ 3 channels × 3 × 30 × 15 s × $0.05–0.10 = ~$200–400; scheduler $29–77; SEO $39–79; MoR fees % of sales → **≈ $450–900/mo (~€400–830)**.
- Human-in-the-loop checkpoints that remain necessary: (1) niche/topic approval (avoid YMYL AI-persona topics); (2) script fact-check & originality (avoid "repetitive" flag); (3) final video QA + AI-disclosure checkbox (YouTube altered/synthetic, TikTok AI label, EU Art. 50); (4) music/asset license check; (5) thumbnail/title truthfulness (no misleading); (6) weekly analytics review & strategy pivot; (7) comment/DM moderation and customer support for paid products; (8) tax/MoR and payouts.
- No tool or stack "guarantees" revenue; the cited YouTube policy actively targets fully automated, low-variance output.

### Gaps
- No verified revenue/RPM benchmarks for faceless channels collected here (other researchers' scope).
