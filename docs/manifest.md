# Update manifest

The launcher finds updates in `https://cursedway-audio.github.io/cwa-releases/manifest.json` (GitHub
Pages, free). It makes no call to `api.github.com`. `manifest.json.sig` next to it is an ed25519
signature over the exact bytes of `manifest.json`; the launcher uses nothing from a manifest whose
signature does not verify.

## Format (schema 1)

```json
{
  "schema": 1,
  "min_launcher": "0.3.10",
  "releases": [
    {
      "tag": "eq-v0.4.0", "title": "CWA EQ 0.4.0", "notes": "...", "published_at": "2026-12-18T12:00:00Z",
      "url": "https://github.com/CursedWay-Audio/cwa-releases/releases/tag/eq-v0.4.0",
      "assets": [{ "name": "CWA-EQ-0.4.0-windows-x64-setup.exe", "size": 123, "url": "https://github.com/CursedWay-Audio/cwa-releases/releases/download/eq-v0.4.0/...", "sha256": "..." }]
    }
  ]
}
```

- `schema`: a launcher that does not know the schema refuses the manifest and asks for a manual update.
- `min_launcher`: the oldest launcher that may use this manifest (file `min-launcher.txt`).
- `releases`: the newest 20 releases of each product (tag `<product>-vX.Y.Z`), drafts left out. `sha256` comes
  from GitHub's asset digest; an asset without one is checked against `SHA256SUMS.txt` by the launcher.

## How it is built

`.github/workflows/manifest.yml` runs on every release event of this repository: it lists the releases with the
workflow's own token, runs `scripts/manifest.py build`, signs with the secret `MANIFEST_SIGNING_KEY`, verifies the
signature against the first line of `manifest.pub`, and deploys the result to Pages. Tests: `python -m unittest discover -s tests`.

## One-time setup (owner)

1. Settings > Pages > Source: **GitHub Actions**.
2. Make a key pair. The private key goes straight into the secret and is never printed:

   ```
   python scripts/manifest.py keygen --private-out key.txt   # prints the public key
   gh secret set MANIFEST_SIGNING_KEY -R CursedWay-Audio/cwa-releases < key.txt
   del key.txt
   ```

3. Put the printed public key as the first line of `manifest.pub` here and in the launcher (`src-tauri/manifest.pub`).

## Key rotation

`manifest.pub` holds one base64 public key per line, newest first. The launcher accepts a signature from any line.

1. Make a new pair (as above, to a new file). Add its public key as the **first** line of `manifest.pub` in the launcher
   and release a launcher. Keep the old line.
2. When most users run that launcher, replace the secret `MANIFEST_SIGNING_KEY` with the new private key and put the new
   public key first in `manifest.pub` here. The next manifest is signed with the new key.
3. Older launchers (which only know the old key) cannot verify it: raise `min-launcher.txt` only after the old
   launchers have been given time to update, and keep the old key in the launcher for one more release.
4. A leaked private key: do steps 1 and 2 at once, drop the old line in the next launcher, and tell users to update by hand.
