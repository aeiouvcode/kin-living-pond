# HANDOFF - goldfish-godot-proc

State as of 2026-12-11 18:25 IST.

> **CORRECTION, 2026-12-14 03:1x IST: the deploy section below cannot run from here, and its "Live is" line is a repo claim, not a
> served-site claim.** Three checks, run in one turn against this sandbox's site clone (`~/ryukin/kl`):
> 1. `git remote get-url origin` prints `https://github.com/aeiouvcode/kin-living-pond.git`, so the clone reads the right object.
> 2. `git push origin main` exits **128**, `fatal: could not read Username for 'https://github.com': terminal prompts disabled`.
>    `deploy.sh` needs the token at `/home/sandbox/.vault/github-push-token-aeiouvcode-7140cf/password`, which does not exist, so
>    the script exits 1 at its fourth line before exporting anything. No deploy could have run tonight.
> 3. `git ls-remote origin refs/heads/main` prints `97b9496cec0c05a23af5c2dc740e189cb9a3913e`, exit 0, equal to local HEAD, whose
>    tree `cd5ebb31` equals the remote's. So the site repo's main IS on the remote, pushed 2026-12-11 20:43 IST when a token
>    existed, and its tree carries `goldfish-godot-proc/g1a78340.pck` and the rest of that build.
>
> Read "Live is g1a78340" as BOTH: the files are in the repository AND the page is served. This note originally said the opposite
> and was WRONG (corrected Dec 14 13:0x): the Pages URL returns 200, titles itself "KIN Goldfish", names build 1a78340, and needs
> WebGL2, which a crawler lacks - so the earlier CRAWL_EMPTY_CONTENT was a crawler artefact on a canvas page, not evidence of
> nothing being served. The page is live and is three days behind the current work. The `origin/main` this clone showed as `3fad160` was a stale remote-tracking ref that
> had never been fetched; one fetch moved it to `97b9496`. Never read a push's success, or a remote's state, off a
> remote-tracking ref.

## What is ready and NOT deployed

Branch `fishp`, commit **b789997**. Two fixes, both measured on the built artifact - the exported pck, Pixel portrait 412x915, seed 7, the same eight frames t 9.03 to 12.53:

| fix | commit | before | after |
|---|---|---|---|
| blossoms draw after the post overlay | 395503c | 446 blossom px per frame (the front 12 only) | 11,226 px per frame (all 52) |
| caption ink instead of white | b789997 | contrast 2.01 to 2.13 to 1 | 7.44 to 7.88 to 1 |

Blossom method: every blossom forced to saturated red at full alpha with nothing else changed, then the red pixels in the frame counted. Before the ordering change only the 12 foreground blossoms survive the post overlay; after it, all 52. Zero red pixels would have meant "not drawn"; 446 meant "drawn, but only the layer whose priority beats the overlay".

Caption method: sRGB relative luminance, brightest text core against the water behind it, same band on all eight frames.

Live is **g1a78340** and stays there until there is authority to deploy. Do not deploy without it.

## Deploy (one command)

```
bash ~/godot/deploy.sh
```

It exports, versions the build from the pck's own md5, commits the versioned files into the site repo, pushes, and then polls the served pck until its md5 matches the local one. It prints `VERIFIED: served <version>.pck matches local md5 <hash>` on success and `NOT VERIFIED` if the CDN has not caught up in ten minutes.

The version is **per build, not per commit**: the exported pck is not byte-deterministic, so two exports of the identical tree produce different md5s (measured: 54aa029 and 1ce3124 back to back). That is fine for this check, because the same file is hashed and then served, so the served hash must equal the local one for the build just pushed. It does mean a version string identifies one deploy, not a source state - never carry a version number from this file, always take it from the script's output.

## Verify the deploy landed (served bytes, not the page loading)

The script does this, but the check by hand is three hashes that must agree:

```
curl -s https://aeiouvcode.github.io/kin-living-pond/goldfish-godot-proc/index.html | grep -o 'build [0-9a-f]*'
curl -s https://aeiouvcode.github.io/kin-living-pond/goldfish-godot-proc/<version>.pck | md5sum | cut -c1-7
md5sum ~/godot/fishp/out/index.pck | cut -c1-7
```

A 200 from the page proves nothing - the CDN caches and serves a stale pck happily. Only the served pck's md5 proves which build is live.

The served-hash check is sound because it hashes the same file that gets served. It proves which deploy is live, not which source produced it: any claim of the form "the live build is commit Z" must come from the source commit, never from the build tag.

## Revert (one command)

```
bash ~/godot/revert.sh
```

It reverts exactly the last deploy commit in the site repo, pushes, and prints the build tag the site now serves. That tag must be the previous build's.

## What is still open

- Subject clipping: 8 of 8 frames clipped at 412x915. Measured on rendered pixels, not on projected vertex samples: against a fish-hidden control at the same t, the fish mask reaches the leftmost and rightmost column in every frame (96 to 310 fish pixels in column 0, 104 to 243 in column 411), so the pair spans the full frame width and both fish are cut. Reference baseline is 24 percent. Not fixed.

  Warning for whoever picks this up: the per-fish projected-extent log that the harness writes is NOT a reliable clip measure. It reported each fish at about 22 percent of the frame width, which would leave 57 percent of the frame empty, while the rendered mask spans the whole width. Use the mask.
- Caustics are static across the landing window.
- The pearl still reads as a uniform scale grid rather than iridescent.
