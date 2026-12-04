---
title: "A phone as a mesh exit: the demo explained"
description: "Four diagrams explain the packet path, peer checks, userspace forwarding and limits of the experimental phone-exit app."
status: "Experimental · remote traffic not yet verified"
date: 2026-12-04
---

# A phone as a mesh exit: the demo explained

This experimental app explores sharing a phone's internet connection with an **authenticated FIPS mesh peer**. It is not a keyless Wi-Fi hotspot or a captive portal. The other device must participate in the mesh.

The purpose is to build and measure a prototype before deciding its permanent architecture. **It does not charge anyone.** Payments, battery cost and dependable background operation remain separate work.

**Current code:** [phone-exit demo, draft PR #2](https://github.com/felixfelix-bot/fips-phone-exit/pull/2), illustrated here at [`6fa0bc04`](https://github.com/felixfelix-bot/fips-phone-exit/blob/6fa0bc04e291b0d7eecfecbc500a48b776caf9f2/shim/src/phone_exit.rs).

**Version clarification:** the earlier post described the narrower implementation in [fork PR #1](https://github.com/felixfelix-bot/fips2go/pull/1). PR #2 is a different implementation: one pinned peer and up to 64 distinct flows, **not** a pinned destination or byte budget. Those earlier limits must not be attributed to this APK. Neither PR is merged.

## 1. What happens to a packet?

![Packet path: peer to phone over the mesh, then through the phone's uplink to the destination; replies return over the mesh.](assets/phone-exit-path.png)

The peer wraps its IPv4 traffic in a mesh packet addressed to the phone. The app checks it, unwraps it and uses its existing userspace forwarder to open an outbound socket. Replies are wrapped back to the peer. The diagram shows the implemented path, **not a completed end-to-end device test**.

## 2. Who is allowed through?

![Admission checks: pinned peer, matching addresses, permitted protocols and packet sizes, and the 64-flow limit.](assets/phone-exit-gate.png)

The mesh supplies authenticated sender identity; the app applies authorization. It checks the outer source against the pinned peer and the inner source against that peer's derived address. TCP and UDP are supported; fragmented inner packets are refused.

In Settings, **Experimental phone exit** is off by default. Enter the buyer's npub, save the pin, then explicitly enable and reconnect. Saving a new pin leaves the feature off; changing the controls stops a live session. These are implementation behaviours being turned into device tests, not a claim that every lifecycle case has passed.

## 3. Why an ordinary Android app can attempt this

![Linux uses privileged raw sockets and kernel forwarding; the Android app can use its existing userspace packet and socket interfaces.](assets/phone-exit-noroot.png)

The Linux exit implementation uses raw sockets, a TUN and kernel networking rules. The Android app instead receives authenticated mesh packets through its in-process channel. It does not need to recreate that Linux raw-socket boundary.

Its existing forwarder calls the Android socket-protection hook to avoid routing outbound traffic back into the VPN. **That hook's actual behaviour on the device still needs verification**; a host test invoking a callback is not the same evidence.

## 4. What the demo limits—and what it does not

![Limits: one pinned peer, 64 flows, no payments; no destination allow-list or byte cap.](assets/phone-exit-limits.png)

A flow limit is **not a data allowance**. A long-lived flow can transfer substantial traffic. There is no destination allow-list in this version, including no demonstrated protection against access to the phone's local network. Use a controlled test network, not an unattended public exit.

## What is actually verified?

The APK is installed on an Android 14 emulator. The PR reports seven Rust phone-exit tests and five config unit tests; its forwarding test uses host loopback. The full host suite still has a failing two-node integration test whose cause needs resolution before claiming an all-green integration result.

**Still unverified:** a real authenticated buyer's traffic through this APK, on-device socket protection, encrypted two-node forwarding, and physical-phone battery, handover and lifecycle behaviour. PRTA device tests are in progress and are not yet green.

The diagrams make the goal and the current boundaries concrete. They do not replace the missing traffic test.
