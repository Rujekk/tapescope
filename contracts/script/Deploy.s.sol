// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {TapeScopeRegistry} from "../src/TapeScopeRegistry.sol";

/// @dev Minimal script cheatcode interface (self-contained; no forge-std).
interface Vm {
    function startBroadcast() external;
    function stopBroadcast() external;
}

/// @notice Deploys TapeScopeRegistry. Target: X Layer TESTNET (chainId 1952) only.
///         Run via scripts/deploy-testnet.sh, which enforces the chain ID and
///         reads the burner key from the local key file (never committed).
contract Deploy {
    Vm internal constant vm = Vm(0x7109709ECfa91a80626fF3989D68f67F5b1DD12D);

    function run() external returns (TapeScopeRegistry registry) {
        vm.startBroadcast();
        registry = new TapeScopeRegistry();
        vm.stopBroadcast();
    }
}
