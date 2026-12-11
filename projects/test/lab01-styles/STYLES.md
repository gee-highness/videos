# Channel look: style tests (8 Dec 2026)

One 12-second script, several looks, so the owner can pick the channel's direction. Channel and host names are not chosen yet.

**Front-runner (owner, 8 Dec 2026): B, cinematic dusk.** Not yet declared final.

| Look | Name | Host in the test |
|---|---|---|
| A | Comic pop | rigged 3D character |
| **B** | **Cinematic dusk** | rigged 3D character |
| B2 | Cinematic, picture host | one still picture over the 3D world |
| C | Clay stop-motion | modelled clay character |
| D | Neon night | screen-faced robot |
| E | Toy world | vinyl fox |
| F | Half 3D, half studio board | the host at a real board, hands pinning cards and drawing lines |

## What every look shares
- Blender, Eevee, 12.5 drawings a second (on twos), rendered 720x1280 and finished at 1080x1920.
- Everything is 3D. The only flat things allowed are a picture host and the cut-outs and cards pinned to the studio board.
- About half of a video can be the studio board, at the same frame rate (owner, 8 Dec 2026).

## Cinematic dusk, as built (`build.py`, style `cinema`)
- Low warm sun, cool blue fill, warm rim on the host, lit windows, AgX with medium-high contrast.
- PBR surfaces with mottling and bump; gold is metal; soft depth of field behind the host and the picture.
- Camera orbits and dollies round each picture; host waist-up in the lower left; captions three words at a time.
- Finish: soft bloom (blended in RGB, never on the colour planes, which turns it purple), vignette, grain.

## Files
- `voice.py` voices, `mix.cjs` soundtrack, `build.py` looks, `studio.py` studio board, `post.cjs` captions and finish, `run.sh` the first batch, `half.sh` the half-and-half cut.
- Each look saves its own `blend/<look>.blend`.
- A private host character is loaded with `HOST_VRM=<path to .vrm>`; its renders are named `-me` and are git-ignored. This repo is public: never copy the file or those renders into it.
