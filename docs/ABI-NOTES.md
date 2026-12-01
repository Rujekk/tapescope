# TapeOut ABI notes — selector provenance

Every read TapeScope performs uses a function selector from one of two cited
sources, and **every selector was verified live against X Layer mainnet**
(chainId 196, RPC `https://rpc.xlayer.tech`) on 2026-12-01 before being used
in the frontend. No signature is guessed: where a canonical Solidity signature
exists, its keccak selector is recomputed and compared.

Sources:
- **TapeKit SPEC.md, Appendix B** (official TapeOut repo,
  https://github.com/TapeOutProtocol/TapeKit) — documented read-only
  interfaces for the factory and processor contracts.
- **TapeOut X Layer Integrity Lens**
  (https://github.com/livastic-vm5-primary-20260911/tapeout-xlayer-integrity-lens)
  — a fellow TapeOut Accelerate entry whose `src/core.mjs` hard-codes the
  selectors it derived for the X Layer deployment; we recomputed each
  candidate signature with `cast sig` and confirmed the live return values.

## Factory — `0x1f09daefa827f02cbb40967cc91b259763760761` (EIP-1967 proxy)

| Read | Selector | Signature / source | Live check (2026-12-01) |
|---|---|---|---|
| Processor count | `0xa94da8a7` | `cpuCount()` — SPEC B.1, `cast sig` match | returned 466 |
| Processor at index | `0x4bc7cbbd` | `cpuAt(uint256)` — SPEC B.1, `cast sig` match | resolves processor contracts |
| Is registered processor | `0x5f5a364f` | `isCPU(address)` — SPEC B.1, `cast sig` match | true for processor #0, false for the market |
| Deploy fee | `0xeb2a5d2c` | `deployFee()` — Lens, `cast sig` match | returned 10000000 (raw) |
| Protocol fee | `0xb0e21e8a` | `protocolFee()` — Lens, `cast sig` match | returned 1000000 (raw) |
| Sealed | `0x631f9852` | `isSealed()` — Lens, `cast sig` match | returned false |
| Owner | `0x8da5cb5b` | `owner()` — standard, `cast sig` match | returned 0xb3d8…3138 |
| Transistor beacon | `0xb3746a25` | `transistorBeacon()` — Lens, `cast sig` match | returned 0x1059…a51b |
| Circuit beacon | `0xddcb22fa` | `circuitBeacon()` — Lens, `cast sig` match | returned 0xf70d…0991c |
| Implementation | — | EIP-1967 slot `0x3608…bbc` via `eth_getStorageAt` | returned 0x336e…4ae2a |

## Processor contract (one per processor; resolved via `cpuAt`) — ERC-721 circuit contract

| Read | Selector | Signature / source | Live check |
|---|---|---|---|
| Name | `0x06fdde03` | `name()` — SPEC B.3 | "OnlyTestXLayer", "My4004", "Xehemoth", "Chess Arena" |
| Next circuit ID | `0x61b8ce8c` | `nextId()` — Lens, `cast sig` match | circuit count = nextId − 1; IDs are 1-based |
| Circuit holder | `0x6352211e` | `ownerOf(uint256)` — SPEC B.3 | `ownerOf(0)` reverts (no circuit 0); `ownerOf(1…)` returns holders |
| Tape-out fee | `0xadfb2b69` | `TAPEOUT_FEE()` — constant getter; `cast sig "TAPEOUT_FEE()"` match (note: `tapeoutFee()` = `0xe01ddd10` **reverts** — wrong signature, not used) | returned 1300000000000000 on every sampled processor |
| Transistor token | `0x6fbd1719` | `transistors()` — Lens, `cast sig` match | returns the per-processor transistor contract |

## Transistor token contract (per processor; NOT a standard ERC-20)

| Read | Selector | Signature / source | Live check |
|---|---|---|---|
| Creator | `0x02d05d3f` | `creator()` — Lens, `cast sig` match | returns processor creator |
| Minted (supply) | `0x4f02c420` | `minted()` — Lens, `cast sig` match | e.g. 100000, 183, 4130 |
| Supply cap | `0x8f770ad0` | `supplyCap()` — Lens, `cast sig` match | 100000 on all sampled |
| Mint price | `0x6817c76c` | `mintPrice()` — Lens, `cast sig` match | 0 / 660000000000000 / 10000000000000000 |
| Protocol fee | `0xb0e21e8a` | `protocolFee()` — Lens, `cast sig` match | 660000000000000 / 1000000 |

`name()`, `symbol()` and `totalSupply()` **revert** on the transistor contract —
it is a custom contract, not an ERC-20, and TapeScope never presents it as one.

## Circuit market — `0xd89f358c48a7B632c9845af2a02A32eB90DD75DB` (EIP-1967 proxy)

| Read | Selector | Source | Live check |
|---|---|---|---|
| Fee | `0x24a9d853` | `feeBps()` — Lens, `cast sig` match | returned 100 (= 1%) |
| Next listing ID | `0xaaccf1ec` | `nextListingId()` — Lens, `cast sig` match | returned 4 |
| Sealed / owner / implementation | as factory | standard | false / 0xb3d8…3138 / 0x38d6…3db6e |

## TapeScopeRegistry (our contract, X Layer testnet 1952)

`attestationCount()` selector `0xa15b9321` (`cast sig` on our own ABI).
Full ABI: `contracts/out/TapeScopeRegistry.sol/TapeScopeRegistry.json` after
`forge build`.
