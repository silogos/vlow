---
name: vlow-type-promo
description: "The promo video type: introduces a product, feature, service or event full screen with big words, no card or avatar. Use when the user asks for an ad, promo, teaser, announcement or launch video, or when writing the script and scenes of a project whose \"type\" is promo."
---

# Video Type: promo

The sentences appear big and are the main picture. The workflow is in the `vlow-studio` skill, how to write scenes in its `SCENES.md`. Example: `examples/studio-promo/`.

## Quick Start

```bash
python3 studio.py new <p> type=promo
```

## Script
- Short: 10–20 seconds, 3–5 scenes. One scene, one message.
- `|` blocks of 3–8 words. Each block fills the screen in turn and has to be read before the next one, so a short sentence stays whole.
  `check` says `line_unread` when a block passes too quickly: remove the `|`.
- The usual order: problem or promise, proof or feature, call to action.
- `*word*` and `_word_` for the single most important word. At most one highlight colour per block.
- Claims, prices and numbers come from the user or a source you can name.

## Three kinds of scene

| Content of `scenes/<id>.html` | Result |
| --- | --- |
| Empty, or only `<sfx>` | a big sentence filling the screen |
| Has content | sentence on top, picture below. In `landscape`: left and right |
| Plus `<full>...</full>` | that content fills the whole screen behind the text: a colour, photo or video |

- The picture area is 900×900 in every format. It is shown at 60–94%, so use text of at least 48 px inside it.
- For a coloured screen, change the text colour too:

```html
<style>
  #root { --text-color: var(--on-accent-2); --highlight-color: var(--on-accent-2); }
  #cta-colour { position: absolute; inset: 0; background: var(--accent-2); }
</style>
<full><div id="cta-colour"></div></full>
```

- 3D or a 3D model over the whole screen: put `<part name="three">` inside `<full>`, and it is drawn in the size of the video. See `vlow-threejs`.
- Showing real results often says more than describing the product: open with one as a clip in `<full>`. In the first scene, `<full>` is there from the first frame.
- Product image: save it in `assets/`, then `<img id="main-product" src="assets/product.png" alt="">`.
- Blender output has the `card` colour as its background. Give it `border-radius: var(--radius)`, or match the video: set `"background"` to the theme's `background` colour.

## Safe area
In `vertical` every part is already placed clear of the buttons and captions of TikTok, Reels and Shorts. That is why the bottom of the screen is empty.
For a video that is also made in `vertical`, keep text in the picture area above about top 720; pictures without text may reach 900.

## Type settings
- `title`: product name, small at the top left, hidden during scenes with `<full>`. `assets/logo.svg`, `.png` or `.webp` replaces it.
- Words too long for the screen shrink automatically. `subtitle.size` sets the base size.
- `avatar` and `toggle` do not exist in this type.

## Motion
- The sentences already move by themselves. One main movement per scene is enough for the picture.
- Sound for scene changes and one accent, not for every word.

## Changing this type
Positions per format are in `layout.json`, structure and transitions in `scene.html`, the coloured background in `background.html`. Changes apply to every promo video.

## Common Mistakes

- A block of one word → usually passes too quickly; join it with its neighbour.
- Invented testimonials, prices or numbers → leave them out until the user provides them.
- Text over a bare photo in `<full>` → add a dark or light layer in between. Use photos the user owns or with a clear licence.
- Text inside `<full>` near the edges → the app's buttons cover it; keep text in the sentence or the picture area.

## See Also

- `vlow-studio` — workflow and scenes
- `vlow-themes` — brand colours
