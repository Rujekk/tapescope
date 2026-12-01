#!/usr/bin/env bash
# Deploy TapeScopeRegistry to X Layer TESTNET (chainId 1952) — the ONLY network
# this script will touch. It refuses to run against any other chain.
#
# Prerequisite: the burner wallet must hold testnet OKB.
#   1. Open https://www.okx.com/xlayer/faucet
#   2. Select OKB on X Layer testnet, enter the burner address printed below,
#      and claim (0.2 OKB/day is more than enough; deployment costs ~0.001 OKB).
#   3. Re-run this script.
#
# The private key is read from ~/workspace/okx-xlayer-tapeout-keys/burner-wallet.txt
# (mode 600, outside this repo) and is never printed or committed.
set -euo pipefail

RPC="https://testrpc.xlayer.tech"
EXPECTED_CHAIN_ID=1952
KEY_FILE="$HOME/workspace/okx-xlayer-tapeout-keys/burner-wallet.txt"
CONTRACTS_DIR="$(cd "$(dirname "$0")/../contracts" && pwd)"

export PATH="$HOME/workspace/tools/foundry:$PATH"

CHAIN_ID=$(cast chain-id --rpc-url "$RPC")
if [ "$CHAIN_ID" != "$EXPECTED_CHAIN_ID" ]; then
  echo "REFUSING: RPC chain ID is $CHAIN_ID, expected $EXPECTED_CHAIN_ID (X Layer testnet)." >&2
  exit 1
fi

BURNER=$(grep -i "^Address" "$KEY_FILE" | awk '{print $NF}')
BALANCE=$(cast balance "$BURNER" --rpc-url "$RPC")
echo "Burner:  $BURNER"
echo "Balance: $BALANCE wei (testnet OKB)"
if [ "$BALANCE" = "0" ]; then
  echo "Burner is unfunded. Claim testnet OKB first: https://www.okx.com/xlayer/faucet" >&2
  exit 1
fi

KEY=$(grep -i "Private key" "$KEY_FILE" | awk '{print $NF}')
cd "$CONTRACTS_DIR"
forge script script/Deploy.s.sol:Deploy --rpc-url "$RPC" --broadcast --private-key "$KEY"

REGISTRY=$(python3 -c "
import json
d = json.load(open('broadcast/Deploy.s.sol/1952/run-latest.json'))
for t in d['transactions']:
    if t['transactionType'] == 'CREATE':
        print(t['contractAddress']); break
")
echo "TapeScopeRegistry deployed at: $REGISTRY"
echo "attestationCount: $(cast call "$REGISTRY" 'attestationCount()(uint256)' --rpc-url "$RPC")"
echo "Explorer: https://www.oklink.com/xlayer-test/address/$REGISTRY"
echo "Next: put this address into frontend/app.js (REGISTRY_ADDRESS) and SUBMISSION docs."
