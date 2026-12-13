# Use an existing Hub identity

## Interfaces

`product:access-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer for
that URL only.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub login --hub-url https://hub.example.org --no-browser
```

### `winter hub login`

Log into the hub — opens the browser to authorize and stores the resulting session token locally. `--paste` uses the
paste-code fallback for a shell with no reachable loopback listener; `--no-browser` still runs the loopback flow,
printing the URL.

```text
winter hub login [--hub-url URL] [--paste] [--no-browser]
```

- `--paste`: Use the paste-code flow (no local loopback listener) instead of opening a browser.
- `--no-browser`: Print the login URL instead of opening it.

**HTTP:** Browser `GET /api/auth/authorize` → client `POST /api/auth/cli/token` (JSON, no saved bearer) → 200 with
`token`. Do not request the authorize URL from the CLI.

**Result:** Print `logged in to URL` only after saving a nonempty token. A cancelled callback, state mismatch or
unsuccessful exchange does not overwrite the saved session. Exchange `code`, `code_verifier` and `redirect_uri` for the
bearer.

### `winter hub logout`

Log out of the hub — deletes the locally stored session token and revokes it at the hub, so it stops resolving even if
it leaked. A no-op (locally) if never logged in; the revoke call is best-effort (a hub already unreachable, or an
already-expired session, does not block the local cleanup).

```text
winter hub logout [--hub-url URL]
```

**HTTP:** `POST /api/auth/logout`. Success: 204.

**Result:** Attempt bodyless revocation even without a stored token, then remove the local entry even if the Hub is
unreachable. Print `logged out of URL`.

### `winter hub rotate-signing-key`

Rotate the hub's signing key: a new key signs from now on, tokens already issued still verify, and the hub needs no
restart. Refused under `auth.mode = "none"`, which has no key. Needs the `user:manage` permission, and under
`auth.mode = "oauth"` a hub session (`winter hub login`).

```text
winter hub rotate-signing-key [--hub-url URL]
```

**HTTP:** `POST /api/auth/rotate-signing-key`. Success: 204.

**Result:** Print `signing key rotated` only after success.

## Flows

Use one session per Hub. Store a JSON map of URLs without trailing slashes to bearer strings in `blizzard/sessions.json`
under the user's configuration directory. Set directory mode `0700` and file mode `0600`. Preserve other entries. A
missing or unreadable file yields no session. Remove the file after deleting its last entry.

Build the authorization query with `client=cli`, `redirect_uri`, random `state` (18 random bytes, unpadded base64url),
`code_challenge` (unpadded base64url of SHA-256 of the PKCE verifier) and `code_challenge_method=S256`.

- Loopback: bind an ephemeral port before opening the URL. Use `http://127.0.0.1:PORT/callback` and wait up to 300 s.
  Reject missing code or mismatched state. `--no-browser` prints the URL but still listens.
- `--paste` takes precedence. Use `urn:ietf:wg:oauth:2.0:oob`, print the URL and prompt `Paste the code` without a
  listener. Exchange using the same redirect URI and verifier within 15 s in either mode.
