# TapeScope — Submission Package

**Project:** TapeScope — the circuit explorer & verification-attestation layer for TapeOut on X Layer.
**Event:** OKX X Layer TapeOut Accelerate (deadline Dec 7, 2026, 23:59 UTC).
**Category:** App / tool that uses TapeOut on-chain data on X Layer (per the event FAQ, interfaces and other components do not need to be on-chain).

## Contents

| File | What it is |
|---|---|
| `SUBMISSION_FORM_ANSWERS.md` | Paste-ready answers for every field of the official Google Form |
| `PITCH_DECK.md` | 10-slide pitch deck (problem → product → business model → roadmap) |
| `DEMO_SCRIPT.md` | Step-by-step demo video script, ≤ 3 minutes |
| `logo.png` | Project logo, 256×256 PNG (form upload) |

The product itself lives in the repo root: `frontend/` (the live explorer),
`contracts/` (the attestation registry), `docs/` (ABI provenance + the live
mainnet snapshot recorded while building).

## The one-paragraph version

TapeOut turns digital circuits into on-chain assets: NAND/LATCH designs are
taped out as circuit NFTs inside processor contracts, traded on a circuit
market, and used to host DeWEB sites. As the ecosystem grows — **466
processors registered on X Layer mainnet** at our 2026-12-01 probe — there is
no neutral place to verify what a processor or circuit actually is, and no
record of who has independently checked a circuit's data. TapeScope is that
place: a live explorer reading TapeOut's factory, market and every processor
contract directly from mainnet, plus a public attestation registry where
verifiers anchor signed, timestamped verdicts about specific circuits.

## How TapeOut data is used (ecosystem integration)

- **Factory** `0x1f09daefa827f02cbb40967cc91b259763760761` (mainnet): processor
  count, per-index processor resolution (`cpuAt`), registry checks (`isCPU`),
  fees, owner, seal status, beacons, EIP-1967 implementation.
- **Every processor contract** (resolved dynamically): name, circuit count
  (`nextId`), tape-out fee (`TAPEOUT_FEE`), transistor token (creator, minted
  supply vs. cap, mint price, protocol fee).
- **Circuits**: ERC-721 lookups (`ownerOf`) inside each processor contract.
- **Circuit market** `0xd89f358c48a7B632c9845af2a02A32eB90DD75DB` (mainnet):
  fee (100 bps at probe), next listing ID, owner, seal status, implementation.
- All reads are plain public-RPC `eth_call` — the exact integration route the
  event FAQ sanctions (“use TapeOut circuits, contracts or onchain data on
  X Layer”). Selectors were taken from the official TapeKit SPEC (Appendix B)
  and a fellow entrant's published reader, recomputed with keccak, and
  verified live — see `docs/ABI-NOTES.md`.

## Honesty labels

- Explorer data: **TapeOut on X Layer mainnet (196), read-only.**
- Attestation registry: **our contract on X Layer testnet (1952)** —
  deployed at `0x56e38555babf525eb1a65b9ffb4f8589d1d13335` (tests 10/10;
  first attestation recorded on-chain, tx
  `0xaff0855ef9b971ec7230e8f79c9f50161d1f58452e143bb4e67ce577145ad1dd`,
  read back and verified).
- No mainnet writes, no wallet requirement, no fabricated numbers: if a read
  fails, the app shows less — never an estimate dressed as data.
