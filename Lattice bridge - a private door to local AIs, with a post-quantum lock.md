# Lattice bridge: a private door to local AIs, with a post-quantum lock

*A project write-up, in the same form as the topic files: what was built, how, the proof, and what is not done.
Built 2 to 5 Dec 2026. Public version written 9 Dec 2026 from the project's own record; addresses, ports, tokens
and file locations on my machine are left out on purpose.*

## In short

- **What it is.** A small Rust server that lets an outside AI coding tool ask questions of two AI models running on
  my home PC, and search my shared research records. It speaks MCP (Model Context Protocol), the standard that lets
  AI apps call tools in another program.
- **What makes it safe to open.** The outside tool can only ask and read. It cannot make the local models touch a
  file, run a tool or use the web. The door is reachable only inside a private network, needs a token, and locks out
  an address after 5 wrong tries.
- **The second lock.** An optional mode serves TLS 1.3 with one key exchange only, X25519MLKEM768, which combines a
  classic method with a post-quantum one. **Measured:** it adds about 0.8 ms per new connection.
- **Status.** Built and tested (30 of 30 tests). The post-quantum mode is built and tested but not yet switched on
  for live use, and the outside clients have not been changed to use it.

## Why build it

Until this, nothing outside my own devices could reach the local models. A collaborator's AI coding tool (Kiro)
needed a way in. Its first plan asked for remote shell access to the PC and to copy a script onto it. A fixed list of
five tools does the same job with far less to trust: the outside tool never gets a shell.

The post-quantum lock came from the "harvest now, decrypt later" worry: someone records encrypted traffic today and
opens it years later with a quantum computer. The private network the bridge rides on (Tailscale, built on WireGuard)
does not claim post-quantum key exchange yet, so the bridge can carry its own.

## What it offers

Five tools: ask the Rust coding model, ask the general model, list the shared records, read one, search them.

## The rules it keeps

1. **No tools, files, web or memory.** A question goes straight to the model and the text comes back. Nobody outside
   can make a model read or change anything on the PC.
2. **The owner comes first.** The bridge never wakes or swaps a model. If a game is running, a local chat is busy, or
   the model isn't loaded, it answers "not now" with the reason, and clients are told to stop rather than retry.
3. **One question at a time**, at most 12,000 characters.
4. **Answers are filtered before they leave.** Private words, drive paths and network addresses are removed. An
   answer that still trips the leak check is withheld.
5. **Reading only from a share pack.** The record tools read three pages that were already filtered for sharing, and
   nothing else. Pages come back 20,000 characters at a time.
6. **Every question is logged** to the same activity log the other AIs write to.
7. **The door itself.** It listens on the private network's address only (not the home network, not the PC's own
   loopback address). Every request needs a random token that is never printed. Five wrong tokens lock that address
   out for 15 minutes. Requests sent from a web page are refused.

## The post-quantum mode

- TLS 1.3 only.
- One key exchange only: **X25519MLKEM768** (classic X25519 combined with NIST's ML-KEM-768). It stays safe unless
  both are broken.
- A client that can't do it gets no connection at all, so nothing quietly falls back to the older lock.
- The bridge has its own certificate; clients pin its SHA-256 fingerprint.

## How we did it

1. Read the client tool's MCP documentation first. It allows plain `http://` only for localhost, so the outside
   machine runs a small local forwarder.
2. Wrote 26 tests before the bridge and watched all 26 fail. Then wrote the bridge, reusing the HTTP reader and the
   share filter that already existed. No new dependencies for the plain mode.
3. Ran it on the private address and called it with curl, the same way the client does.
4. For the post-quantum mode, wrote 4 more tests first: a post-quantum client gets in and the key exchange used is
   X25519MLKEM768; a client offering only X25519 gets nothing; the replies over TLS match the plain ones; the
   certificate is made once and kept.
5. Measured the cost with two bridges on the same machine, one plain and one TLS. Each request was a new connection
   plus one tool-list call. Checked the lock again with OpenSSL, a separate TLS program not built by us.

## Proof

- **Tests:** 30 of 30 bridge tests pass (26 for the bridge, 4 for the post-quantum mode). The count of 30 was
  re-checked in the test file when this public version was written.
- **Settings re-checked in the code** for this version: TLS 1.3 only, X25519MLKEM768 only, 5 failures, 15 minutes,
  12,000 characters, 20,000-character pages, MCP protocol version 2025-06-18.
- **Live checks on the private address:** no token got 401; `initialize` answered with protocol version 2025-06-18;
  all 5 tools were listed; the list showed the 3 shared records; a search found lines; a read returned page 1 of
  995,323 characters with the next offset; a Rust question got a correct one-sentence answer from the loaded model;
  the loopback address got no answer, as intended.
- **Speed (Measured),** median of 50 and then 200 runs each: plain 0.47 ms and 0.62 ms; post-quantum TLS 1.25 ms and
  1.44 ms. All 500 requests answered 200. A model answer takes seconds, so the added time is too small to notice.
- **Independent check:** OpenSSL 3.5 with `-groups X25519MLKEM768` connected ("Negotiated TLS1.3 group:
  X25519MLKEM768"); with `-groups X25519` it was refused (handshake failure, alert 40).
- **What you cannot check here.** The code, the tests and the speed program stay on my machine, and the speed output
  was not kept as a file. The numbers above are from the project record of 2 and 5 Dec 2026.

## Not yet done

- The post-quantum mode has not been run on the private network; the plain mode is still the default there.
- The two outside clients (the MCP forwarder and a small Rust command-line tool) have not been changed to use it.
- The collaborator's tool connecting from their own machine had not been confirmed when the record was written.
- The bridge starts only when started by hand.

## The idea behind it

Guards around a model, and an audit trail for every action: see
[13 Techniques, explained](13%20Techniques%2C%20explained.md) and
[11 Several AIs on several machines](11%20Several%20AIs%20on%20several%20machines.md) (one door, one direction, a
fixed job list instead of a remote shell).

## References

- Model Context Protocol, specification version 2025-06-18: modelcontextprotocol.io
- NIST, *FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard* (ML-KEM), 2024
- E. Rescorla, *The Transport Layer Security (TLS) Protocol Version 1.3*, RFC 8446, 2018
- K. Kwiatkowski et al., *Post-quantum hybrid ECDHE-MLKEM Key Agreement for TLSv1.3*, IETF Internet-Draft
  (defines X25519MLKEM768)
- rustls (the Rust TLS library) with the aws-lc-rs cryptography provider, version 1.19.0, which supplies
  X25519MLKEM768
- OpenSSL 3.5 (used as the independent client)
- Tailscale documentation on its encryption (read 5 Dec 2026: no post-quantum key exchange claimed yet)
