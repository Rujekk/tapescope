# Submission Form Answers — OKX X Layer TapeOut Accelerate

Form: https://forms.gle/EoDNbxQ65dev1wFd9
(“OKX X Layer TapeOut Accelerate: Tapeout Registration” — deadline Dec 7, 2026, 11:59 PM UTC.
Submitting requires a signed-in Google account. Each block below is paste-ready for one field.)

---

**Full Name** *
```
Jamaludin
```

**Nationality** *
```
Indonesia
```

**Project name** *
```
TapeScope
```

**Logo upload (256×256, ≤10 MB)** *
```
Upload: SUBMISSION/logo.png (256×256 PNG, 15 KB)
```

**Telegram handle** *
```
@ForbinN
```

**Project X Account** *
```
@Rujekkkk (https://x.com/Rujekkkk)
```
*(Resolved 2026-12-01 by the user: use his personal @Rujekkkk.)*

**Team contact email** *
```
syngnaniii@gmail.com
```

**Team size (max 4)** *
```
1
```

**Team background** *
```
Solo builder (Jamaludin, Indonesia) focused on on-chain tooling and smart-contract security. Recent shipped builds (Nov–Dec 2026): AgentOdds, a binary prediction-market program on Solana devnet; AgentVault HSK, an ERC-4626 vault with EIP-712 session grants (HashKey Chain testnet); AgentSpend Rail, an x402-paying agent with an ERC-8004 identity on Celo mainnet; AgentBounty, a reactive-contract bounty protocol (Reactive Network). Plus static-audit bug-bounty work across EVM protocols. TapeScope was researched, built and tested solo during the event window: live mainnet data integration, a dependency-free static frontend, and a Foundry-tested attestation registry.
```

**Elevator pitch** *
```
TapeScope is the trust layer for TapeOut on X Layer: a live circuit explorer that reads every processor and circuit straight from mainnet — factory, market, creators, supplies, fees, circuit holders — plus a public attestation registry where anyone who re-verifies a circuit's on-chain data anchors a signed, timestamped verdict. Buyers verify before they buy, honest creators build a public track record, and marketplaces and DeWEB hosts can price trust on evidence instead of claims. No wallet needed to read; every number comes from a live eth_call.
```

**GitHub repo link** *
```
https://github.com/Rujekk/tapescope
```

**Demo video link (max 3 min)** *
```
PENDING — parent uploads to YouTube
```

**Project website** (optional)
```
https://rujekk.github.io/tapescope/
```

---

## Supporting facts for the description fields (verified live, 2026-12-01)

- TapeOut factory (X Layer mainnet): `0x1f09daefa827f02cbb40967cc91b259763760761` — 466 processors at block 77,359,302.
- TapeOut circuit market (X Layer mainnet): `0xd89f358c48a7B632c9845af2a02A32eB90DD75DB` — fee 100 bps, next listing ID 4.
- TapeScope uses TapeOut **on-chain data on X Layer** via public-RPC `eth_call` (factory `cpuCount`/`cpuAt`/`isCPU`, per-processor `name`/`nextId`/`TAPEOUT_FEE`/`transistors`, transistor `creator`/`minted`/`supplyCap`/`mintPrice`, circuit `ownerOf`, market `feeBps`/`nextListingId`) — the integration route the event FAQ sanctions for apps/tools.
- TapeScopeRegistry (our contract): X Layer **testnet** (chainId 1952) — built, 10/10 Foundry tests passing, DEPLOYED at `0x56e38555babf525eb1a65b9ffb4f8589d1d13335`; first attestation recorded on-chain (tx `0xaff0855ef9b971ec7230e8f79c9f50161d1f58452e143bb4e67ce577145ad1dd`, read back and verified). Live app: https://rujekk.github.io/tapescope/ — source: https://github.com/Rujekk/tapescope
- No entry fee, no mainnet spend, no wallet connection was needed to build or run TapeScope's explorer.
