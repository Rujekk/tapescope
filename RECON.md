# TapeOut on X Layer — Technical Recon (2026-12-01)

Read-only research. Every fact has a source URL. Anything not verifiable is marked NOT VERIFIED.

## ⚠️ Correction to the task brief: X Layer testnet chain ID
The current X Layer testnet chain ID is **1952**, not 195 (195 was the legacy testnet; the network was upgraded in Aug 2025). Mainnet = 196, RPC `https://rpc.xlayer.tech`, testnet RPC `https://testrpc.xlayer.tech`.
Sources: https://www.diadata.org/map/web3-builder-hub/x-layer-testnets/ · https://cryptoer.net/how-to-add-the-x-layer-network-to-metamask-manual-and-chainlist-methods/ · https://allswap.io/chains/xlayer

---

## Q1. TapeOut protocol contracts on X Layer mainnet (chainId 196)

TapeOut (by Blonskr; native token BEM) originated on BNB Chain and expanded to X Layer and Base. tapeout.work reads **461 processors / 12,355 circuits on X Layer** "from the factory on that chain" (crawled 2026-12-01). Source: https://tapeout.work/

| Address | What it is | Source | Verified on OKLink? |
|---|---|---|---|
| `0x1f09daefa827f02cbb40967cc91b259763760761` | **CPU / processor factory** — registry of processors (CPUs); holds CPU count (387→388 observed Oct 2026), creation/protocol fees, owner, `isSealed`. It is an **upgradeable EIP-1967 proxy** (implementation slot changed between blocks 73,915,245 → 73,947,001) | https://dev.to/livasticvm5primary20260911/two-x-layer-blocks-20-contract-fields-2-observed-changes-with-json-proof-4on4 and https://github.com/livastic-vm5-primary-20260911/tapeout-xlayer-integrity-lens | NOT CONFIRMED — the OKLink address page resolves (https://www.oklink.com/xlayer/address/0x1f09daefa827f02cbb40967cc91b259763760761) but the text fetch exposes no verification badge/contract tab |
| `0xd89f358c48a7B632c9845af2a02A32eB90DD75DB` | **Circuit market** — circuit NFT marketplace; fee in bps, listing counter, owner, sealing status, EIP-1967 implementation slot | Same dev.to article + GitHub repo above | NOT CONFIRMED — OKLink page fetch failed; no badge evidence obtained |

Key structural facts:
- There is **no single static "circuit NFT contract" address to hardcode**: each processor is its own contract, resolved dynamically from the factory registry by index (the Integrity Lens "resolves its circuit contract and transistor token" per CPU index). Source: https://github.com/livastic-vm5-primary-20260911/tapeout-xlayer-integrity-lens
- Per-processor data readable from the resolved contracts: mint supply, creator, unit mint fee, protocol fee, tapeout fee, last circuit ID. Source: same repo.
- **BEM exists on X Layer via an official bridge**, backed 1:1 by BEM locked on BNB Chain; bridge contracts are owned by a 3-of-5 Safe multisig (`0xb3d8…3138`). Bridge contract addresses themselves were NOT extracted. Source: https://tapeout.work/
- **TapeRelay** (official TapeOut-team XIP with X Layer) has exactly 3 contracts on X Layer mainnet — node registry, node directory, payment — deployed 2026-11-10. Addresses NOT extracted. Source: https://www.kucoin.com/news/insight/X/6afd698a9278e40007d87d41
- ⚠️ **Name-collision trap**: "TapeOut X / TAPEOUTX" tokens on X Layer (e.g. `0x16aa672dda63f5acd0de098c04c4a3e957d1eeee`, `0x4d1019fbae8dcbeb73e22c21512e26b87cdaeeee`, `0x21d6359cab338ea54705e7d04efbaadd9020eeee`) are **unrelated memecoins, NOT the TapeOut protocol** (whose token is BEM). Source: https://www.bitrue.com/blog/tapeout-x-tapeoutx-price-contract-address-how-to-buy

## Q2. How a third party reads a taped-out circuit's on-chain data

- **Plain public JSON-RPC `eth_call` against the official X Layer RPC endpoints — no wallet, no API key, no SDK required.** The Integrity Lens (built during this same hackathon) does block-pinned reads of: factory (CPU count, fees, owner, `isSealed`, EIP-1967 implementation), market (fee bps, listing counter, owner), and per-CPU contracts (circuit contract, transistor token, mint supply, creator, fees, last circuit ID). Function selectors were derived with standard Keccak-256. Sources: https://github.com/livastic-vm5-primary-20260911/tapeout-xlayer-integrity-lens · https://dev.to/livasticvm5primary20260911/two-x-layer-blocks-20-contract-fields-2-observed-changes-with-json-proof-4on4
- **Netlist / gate data**: a circuit's netlist lives immutably on-chain in its circuit contract; third-party contracts can recompute any NAND/LATCH/REF wire from it (Overclock's dispute contract does exactly this), and circuits expose a `step()` execution entry. Gate counts are derivable from the netlist. Source: https://overclock-board.onrender.com/
- **Ownership**: a circuit NFT is bound to an ERC-6551 container; whoever holds the circuit owns the container/service. Source: https://lightnow.ai/servers/io.github.BruceLanLan/tapeapi
- **Documented contract interfaces (DeWEB side)**: the official TapeKit repo's `SPEC.md` Appendix B documents the factory, opener, processor, container, SiteRegistry and DomainBinding interfaces, and the kernel JS API (`createKernel`, `kernel.resolve`, `kernel.openSite`, `site.get`…). Caveat: TapeKit as documented reads **BNB Chain**; an X Layer mode for the kernel was NOT confirmed in its README. Sources: https://github.com/TapeOutProtocol/TapeKit (repo root, README + documentation index)
- **Public data APIs (third-party, free)**: tapeout.work Open API — `/api/v1/processors`, `/api/v1/market-overview`, `/api/v1/events`, `/api/v1/creators`, `/api/v1/export.csv` — but its registry coverage is primarily BNB Chain; for X Layer it only publishes factory-derived counts. Source: https://tapeout.work/
- **TapeAPI SDK** (`@tapeapi/sdk`, via GitHub release) does signed, multi-node-agreement reads across BNB Chain / X Layer / Base; a free public read service exists. Source: https://lightnow.ai/servers/io.github.BruceLanLan/tapeapi
- NOT VERIFIED: the "NetLayerLabs/Cerebr TAPEOUT.md" interface report cited by the Integrity Lens as its ABI reference could not be retrieved in this recon.

## Q3. Is TapeOut on X Layer TESTNET (chainId 1952)?

**No evidence of a deployment; affirmative evidence it is mainnet-only.**
- A fellow hackathon participant (ViperX) states it directly: *"The TapeOut factory exists only on mainnet, so the vault, router and guardian moved there too"* — they relocated their whole stack to X Layer mainnet for this hackathon for that reason. Source: https://docs.viperx.site/roadmap
- No testnet factory/processor address appears in any source checked (official site coverage, tapeout.work three-chain reads are BSC / X Layer mainnet / Base mainnet).
- Overclock's "v2 on testnet" refers to its own contract and does not name the chain; it is not evidence of a TapeOut protocol testnet deployment. Source: https://overclock-board.onrender.com/

## Q4. X Layer testnet faucet

- **Official faucet: https://www.okx.com/xlayer/faucet** (reached via the official OKX developer docs). Dispenses testnet OKB (page also lists USDG and more). Sources: https://www.okx.com/xlayer/faucet · https://web3.okx.com/onchainos/dev-docs/xlayer/developer/bridge/get-testnet-okb-from-faucet
- **Amount/limit**: max **0.2 OKB per user per day**. Source: official docs above.
- **Requirements per official docs**: enter a wallet address; connecting a wallet plugin is optional (it only auto-fills the address). No OKX account is mentioned. **Captcha: not mentioned in the official docs — could NOT be verified either way from text sources.**
- Third-party alternative (NOT official): https://faucet.zalalena.com/xlayer — requires hCaptcha, 10 claims/day, 60-min cooldown.

## Q5. Hackathon submission form

- The event page requires submission "through the submission form" by **Dec 7, 2026, 23:59 UTC (provisional)**. Source: https://web3.okx.com/xlayer/build-x-series
- The form is a **Google Form linked from the Build X page** (per opengrants.io's program guide). Source: https://opengrants.io/guides/crypto-grants/
- **The exact form URL could NOT be extracted** — the event page is JS-rendered and its anchor hrefs are not exposed to text fetch; web search did not surface the form link. (Do NOT confuse it with `forms.gle/81S2gnFCzqSoeDEA7`, which belongs to the separate OKX Dev Day 2026 event.) A live-browser visit to the event page is needed to capture the URL and the form's literal fields.
- Required content, per the event page (these are what the form must collect):
  - Project description covering: product/service, target users and how to reach them, revenue model, why users would pay and keep using it (circuit/tool/mechanism projects: use cases + commercial applications instead).
  - Circuit projects: **processor contract address + circuit ID**.
  - Websites/apps/tools: **access link** + which TapeOut ecosystem projects/features they use.
  - Existing projects: description of the substantial new development done during the event.
  - Demo video ≤ 3 min recommended (problem, core features, users/business model, TapeOut usage).
  - No entry fee or deposit appears anywhere in the rules. Winners must later provide a self-custody wallet and pass identity checks (payout stage only).

## Q6. DeWEB / TapeKit minimum viable integration — cheapest legitimate route

**Cheapest legitimate route (FREE, proven in this very hackathon): a read-only "uses TapeOut on-chain data on X Layer" app.**
- Read the X Layer mainnet factory/market/circuit contracts via public RPC `eth_call` (block-pinned) and build an explorer/verifier/dashboard on top. Cost: **zero** — no wallet, no OKB, no BEM, no deployment, no purchase. Precedent: the TapeOut Integrity Lens did exactly this as a TapeOut Accelerate entry ("Live, read-only, no wallet, zero gas"). Source: https://github.com/livastic-vm5-primary-20260911/tapeout-xlayer-integrity-lens
- This route is explicitly sanctioned by the event FAQ: *"You may build using existing TapeOut processors, circuits and developer tools"* and *"Your project must use TapeOut circuits, contracts or onchain data on X Layer and provide the relevant addresses. Interfaces and other components do not need to be deployed onchain."* Source: https://web3.okx.com/xlayer/build-x-series
- Reading existing DeWEB sites is also free: the TapeKit service-worker gateway (https://tapekit.org/) and kernel (MIT, CC0 spec) open tape:// sites in a normal browser with no wallet. Source: https://github.com/TapeOutProtocol/TapeKit

**BLOCKERS (real money and/or the user's personal wallet/account) — flagged explicitly:**
1. 🚫 **Taping out your own circuit / minting NAND-LATCH transistors**: requires a personal wallet and mainnet spend (transistors are minted/burned in BEM; X Layer gas in OKB; BSC gas in BNB). Not free.
2. 🚫 **Publishing your own DeWEB site**: requires owning a circuit NFT + its on-chain container and paying name activation (the TapeKit SPEC includes an "activation (payment) check"). Buying/minting the circuit costs real funds. (Reading others' sites stays free.)
3. 🚫 **TapeCode.ai** (official AI app builder): requires wallet login **plus a BEM balance** sent to the official treasury. Source: https://tapeout.link/
4. 🚫 **TapeRelay storage beyond the free tier**: extra storage is paid in BEM; identity is tied to owning a TapeOut circuit. Source: https://www.kucoin.com/news/insight/X/6afd698a9278e40007d87d41
5. ⚠️ **Deploying your own contract on X Layer testnet (1952)** is free (faucet OKB, address-only claim) — but since the TapeOut factory is mainnet-only (Q3), a testnet contract cannot call TapeOut directly; the TapeOut-data leg of any entry must read **mainnet (196)**, which is free via RPC. A testnet deployment is optional garnish, not a substitute.
6. ⚠️ Winners only, later: payout requires a self-custody wallet + identity checks (event terms §7–8). Not needed to build or submit.

### Bottom line
A zero-cost, fully legitimate entry shape exists: **own frontend/tool (off-chain is allowed) + live reads of TapeOut mainnet contracts on X Layer (factory `0x1f09…760761`, market `0xd89f…75DB`, per-processor contracts resolved from the factory) + the TapeOut contract addresses cited in the submission form.** Anything that tapes out, mints, publishes a DeWEB site, or uses TapeCode needs the user's wallet and real OKB/BEM — stop there.
