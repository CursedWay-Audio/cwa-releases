#!/usr/bin/env python3
"""Builds, signs and verifies the launcher's update manifest.

  manifest.py build --releases releases.json --out manifest.json [--min-launcher 0.3.10] [--per-product 20]
  manifest.py sign --manifest manifest.json --out manifest.json.sig     (key: env MANIFEST_SIGNING_KEY)
  manifest.py verify --manifest manifest.json --sig manifest.json.sig --public-key <base64>
  manifest.py keygen --private-out key.txt                              (prints only the public key)

Keys and signatures are base64: a 32-byte ed25519 seed, a 32-byte public key, a 64-byte signature over the
exact bytes of manifest.json. The private key is never printed.
"""
import argparse
import base64
import json
import os
import re
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SCHEMA = 1
NOTES_LIMIT = 8000
# Only files of this repository's releases are listed: the launcher refuses any other address.
DOWNLOAD_PREFIX = "https://github.com/CursedWay-Audio/cwa-releases/releases/download/"
TAG = re.compile(r"^(?P<slug>[a-z0-9-]+)-v(?P<version>\d+(?:\.\d+)*)$")


def version_key(text):
    return tuple(int(p) for p in text.split("."))


def build(releases, min_launcher="0.3.10", per_product=20):
    """The manifest for a GitHub release list (the REST API shape). Drafts and tags that are not
    `<product>-vX.Y.Z` are left out; each product keeps its newest `per_product` releases."""
    by_slug = {}
    for r in releases:
        m = TAG.match(r.get("tag_name", ""))
        if r.get("draft") or not m:
            continue
        by_slug.setdefault(m["slug"], []).append((version_key(m["version"]), r))
    out = []
    for slug in sorted(by_slug):
        newest = sorted(by_slug[slug], key=lambda p: p[0], reverse=True)[:per_product]
        for _, r in newest:
            assets = []
            for a in r.get("assets", []):
                url = a.get("browser_download_url", "")
                if not url.startswith(DOWNLOAD_PREFIX):
                    continue
                entry = {"name": a["name"], "size": a["size"], "url": url}
                digest = a.get("digest") or ""
                if digest.startswith("sha256:"):
                    entry["sha256"] = digest[7:].lower()
                assets.append(entry)
            out.append({
                "tag": r["tag_name"],
                "title": r.get("name") or r["tag_name"],
                "notes": (r.get("body") or "")[:NOTES_LIMIT],
                "published_at": r.get("published_at") or "",
                "url": r.get("html_url") or "",
                "assets": sorted(assets, key=lambda a: a["name"]),
            })
    return {"schema": SCHEMA, "min_launcher": min_launcher, "releases": out}


def encode(manifest):
    return (json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def private_key(text):
    seed = base64.b64decode(text.strip(), validate=True)
    if len(seed) != 32:
        raise ValueError("the signing key must be a base64 32-byte ed25519 seed")
    return Ed25519PrivateKey.from_private_bytes(seed)


def sign(data, key_text):
    return base64.b64encode(private_key(key_text).sign(data)).decode() + "\n"


def verify(data, sig_text, public_key_text):
    try:
        Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key_text.strip(), validate=True)).verify(
            base64.b64decode(sig_text.strip(), validate=True), data)
        return True
    except (InvalidSignature, ValueError):
        return False


def new_key():
    key = Ed25519PrivateKey.generate()
    seed = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(seed).decode(), base64.b64encode(public).decode()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--releases", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--min-launcher", default="0.3.10")
    b.add_argument("--per-product", type=int, default=20)
    s = sub.add_parser("sign")
    s.add_argument("--manifest", required=True)
    s.add_argument("--out", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--manifest", required=True)
    v.add_argument("--sig", required=True)
    v.add_argument("--public-key", required=True)
    k = sub.add_parser("keygen")
    k.add_argument("--private-out", required=True)
    a = p.parse_args(argv)

    if a.cmd == "build":
        with open(a.releases, encoding="utf-8") as f:
            releases = json.load(f)
        if isinstance(releases, list) and releases and isinstance(releases[0], list):
            releases = [r for page in releases for r in page]  # `gh api --paginate --slurp`
        with open(a.out, "wb") as f:
            f.write(encode(build(releases, a.min_launcher, a.per_product)))
    elif a.cmd == "sign":
        key = os.environ.get("MANIFEST_SIGNING_KEY")
        if not key:
            sys.exit("MANIFEST_SIGNING_KEY is not set")
        with open(a.manifest, "rb") as f:
            signature = sign(f.read(), key)
        with open(a.out, "w") as f:
            f.write(signature)
    elif a.cmd == "verify":
        with open(a.manifest, "rb") as f, open(a.sig) as g:
            if not verify(f.read(), g.read(), a.public_key):
                sys.exit("signature does not match")
    else:
        private, public = new_key()
        with os.fdopen(os.open(a.private_out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
            f.write(private + "\n")
        print(public)


if __name__ == "__main__":
    main()
