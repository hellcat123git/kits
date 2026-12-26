# Research: free 24/7 servers for running local LLMs
As of 2026-12-26 · Effort: standard · Single lead, lanes merged (services-docs, community, risks)

## 0. Access notes
Reddit, dev.to and direct GitHub pages were blocked. No account was created and nothing was benchmarked in this run.
"Official" below means the provider's own page was read; everything else is labelled.

## 1. TL;DR
- **Use Oracle Always Free (Arm).** It is the only free, always-on, no-end-date server found with enough RAM for a useful LLM.
- It is smaller than older guides say: **2 cores / 12 GB**, down from 4 / 24, since June 2026 [S1][S2].
- Expect small models (2B-4B) at single-digit tokens/s. No free 24/7 GPU was found.
- **Best alternative: a PC or old laptop you already own**, kept on, reached through Tailscale or a Cloudflare tunnel. No hosting fee; you pay for power.
- Hugging Face Docker Spaces, formerly the usual second choice, now need a paid plan [S3].

## 2. Comparison
| Option | Free hardware | 24/7? | Ends? | Card? | Runs an LLM? | Verdict |
|---|---|---|---|---|---|---|
| Oracle Arm A1 | 2 OCPU, 12 GB, 200 GB disk [S1] | Yes | No | Yes [S4] | 2B-4B well, 8B slowly | **Pick** |
| Own PC/laptop + tunnel | Whatever you have | If left on | No | No | Depends; a GPU beats every row here | **Backup / maybe better** |
| Lightning AI free Studio | CPU, 16 GB [S5] | Restarts every 4 h | No | No | Yes, with interruptions | Testing |
| Kaggle | 2x T4, about 30 GPU h/week, 12 h sessions [S6, secondary] | No | No | No | Yes, much larger models | Bursts only |
| Google Cloud e2-micro | 1 GB RAM [S4] | Yes | No | Yes | No | Skip; IPv4 is about $3.65/month |
| Oracle AMD micro | 2 VMs, 1/8 OCPU, 1 GB each [S1] | Yes | No | Yes | No | Useful only as a proxy |
| Azure for Students | 1 GB VMs + $100 credit [S7] | Yes | 12 months, renewable while a student | No | Only by spending credit | Temporary |
| AWS | $100-200 credit [S8] | Yes | 6 months at most | Mostly no [S4] | While credit lasts | Temporary |
| Hugging Face Docker Space | 2 vCPU, 16 GB | Sleeps when unused | - | - | - | Paid plan needed to create [S3] |
| Fly.io / Render / Codespaces | 0.5 GB / 0.5 GB / 60 h a month [S4] | No or too small | - | - | No | Skip |

## 3. What fits on Oracle's 2 cores / 12 GB
Measured by others, not by us:
- The old 4-core/24 GB Oracle machine ran Qwen2.5-3B Q4 at **about 10.6 tokens/s** in llama.cpp [S9].
- **Our estimate** for today's 2 cores: roughly half, **about 5 tokens/s** for a 3B model and 2-3 for an 8B.
- A different 2-core Arm board: Qwen3.5 0.8B 12.3, Qwen3.5 2B 5.9, Gemma 4 E2B 4.6 tokens/s [S10, via search summary].

Start with Qwen3.5 2B or Gemma 4 E2B at Q4. Long prompts are slow too, so this suits chat, summaries, tagging and
background jobs. It is too slow for coding agents.

## 4. Oracle risks
- **Out of capacity** errors are common. Oracle suggests waiting, another availability domain, or upgrading to Pay As You Go [S1].
- **Idle reclaim:** an instance can be taken if, over 7 days, CPU (95th percentile), network *and* memory are all under 20% [S1].
  Keeping a model over about 2.4 GB in RAM should avoid it. Use llama.cpp `--mlock --no-mmap` so it counts as used memory
  (our inference, not Oracle guidance).
- **Pay As You Go** gets capacity more easily, but it can bill you. One user reports a temporary $100 verification hold [S11].
- **"PAYG still gets 4/24 free" is not safe.** Support emails reportedly say so [S2] and one user was not charged [S11], but Oracle's docs
  say 2/12 for all tenancies [S1], and a PAYG user with a 4/24 server reports a billing alert firing [S12]. Stay within 2/12.
- Signup rejects some valid cards. The home region can't be changed later (UNVERIFIED this run), and free Arm VMs exist only there [S1].
- The allowance was cut once without an announcement [S2]. Keep backups.

## 5. Next steps
1. Check whether you have a spare machine with 8 GB+ RAM or any GPU. If so, that may beat Oracle.
2. Otherwise sign up for Oracle's free tier. Choose the home region carefully.
3. Create one `VM.Standard.A1.Flex` with 2 OCPU / 12 GB and Ubuntu Arm. Stay on the free account first.
4. Install Ollama or llama.cpp, pull a 2B-4B Q4 model, and measure real tokens/s.
5. Connect with Tailscale. Do not open the Ollama port to the internet: it has no login by default.
6. If Oracle has no capacity for several days, consider Pay As You Go with a $1 budget alert. An alert warns; it does not stop charges.

## 6. If the model does not have to be self-hosted
NVIDIA's hosted API listed 33 models on a live call today, including `qwen/qwen4-35b-a3b`. Forum users report 40 requests/min
and no production use [S13, unofficial]. A free Oracle VM running your app 24/7 and calling an API like this is far faster than
a model on 2 CPU cores, but your prompts leave your server.

## Sources
- [S1] https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm (official)
- [S2] https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/
- [S3] https://huggingface.co/docs/hub/spaces-overview (official)
- [S4] https://fastero.com/blog/free-vps (secondary, re-checked by its author 2026-12-25)
- [S5] https://lightning.ai/pricing (official)
- [S6] https://fastero.com/blog/kaggle-vs-colab (secondary, via search summary)
- [S7] https://azure.microsoft.com/en-us/free/students (official)
- [S8] https://aws.amazon.com/free/ (official)
- [S9] https://tiffena.me/blog/ai-infrastructure/benchmark-cpu-only-llm-inference-oracle-ampere-a1-llama.cpp-ollama-docker/
- [S10] https://insiderllm.com/guides/best-models-under-3b-parameters/ (via search summary)
- [S11] https://fullmetalbrackets.com/blog/oci-free-tier-breakdown
- [S12] https://news.ycombinator.com/item?id=49183750 (user comments)
- [S13] https://forums.developer.nvidia.com/t/is-nim-free/369368 (via search summary)
