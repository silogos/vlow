# Scenes

Part of the skill `vlow-studio`; read `SKILL.md` first.

## Writing scenes

`scenes/<id>.html` holds only `<style>`, the content of the picture area and `<script>`. Subtitles, background and title are added for you.
The size of the area depends on the type (explainer 768×820, promo 900×900, film 1920×1080, interview 1080×1920) and is the same in every format.
`build` creates a skeleton for scenes without a file. Complete examples are in `examples/`.

```html
<style>
  #hook-number { position: absolute; left: 20px; top: 300px; width: 728px; text-align: center; font-weight: 900; font-size: 112px; color: var(--accent-1-text); }
</style>
<div id="hook-number">0</div>
<script>
  pop('#hook-number', at('slow'));
</script>
```

Available in `<script>` (times are seconds since the scene started):

- `at('word')`, `end('word')`: when the word starts and stops being spoken. `at('word', 2)` for its second appearance in that scene.
  Case and punctuation are ignored. A word that is not in the script makes `build` fail and name the file.
- `loud(t)`, `SENTENCES`: how loud the voice is at second `t` (0 to 1), and `[[start, stop], ...]` of every sentence, for mouths and anything else that moves with the voice. Lips that form every sound: skill `vlow-lipsync`.
- `DUR`: length of the scene. `START`: the second at which it begins in the video, for things that run on from one scene to the next.
- `enter(sel, t)`, `pop(sel, t)`, `pulse(sel, t, size)`, `hide(sel, t)`
- `count(sel, from, to, t0, t1, format)`: a running number.
- `C`: theme colours, such as `C.accent1`, `C.accent2Text`. In CSS: `var(--accent-1)`, `var(--accent-2-text)`. The list is in the `vlow-themes` skill.
- `tl`: the GSAP timeline, for any other motion. `$`: `document.querySelector`.

Outside `<script>`: `<sfx name="pop" at="at('slow')">` places a sound, and `{{visual('name')}}` places a picture or clip: `assets/visual/<name>.mp4` or `.png` from any tool, or the result of a visual tool in `video.json`. In `<script>`, `loadModel('name')` opens a 3D model, `assets/visual/<name>.glb`: skill `vlow-blender-live`. `<theme name="chalkboard">` gives this one scene other colours and fonts: skill `vlow-themes`.

Drawings, styles or helpers shared by several scenes go in `scenes/parts/<name>.html` and are included with `<part name="<name>">`. Parts every video can use are in `vlow-visuals/parts/` (3D lines), `vlow-threejs/parts/` (3D in the browser) `vlow-blender-live/parts/` (3D models), `vlow-realistic/parts/` (outdoor places), `vlow-lipsync/parts/` (mouths) and `vlow-templates/parts/` (characters and things in 31 looks). A part may include other parts.
Inside them, write ids and classes with the prefix `@-` (such as `id="@-panel"`); `build` replaces it with the prefix of the scene using it.

## How a scene looks

Advice for every type; the type's skill has the exact sizes and may say otherwise.
- One big picture per sentence. Every element explains something; no decoration.
- Text is at least 28 px on screen. The type's skill gives the minimum inside a scene.
- An element enters when its word is spoken, not at a fixed second.
- What to draw, and with which tool: skill `vlow-visuals`.

## The first second

A suggestion, not a rule. The voice starts a moment after the picture, so when everything waits for its word, the video opens on an empty screen.
It often helps to show the main picture of the first scene from the start, still or dim, and to let it light up, move or break when its word is spoken.
- For that one element, write `opacity: 0.35` in its CSS and `tl.to('#hook-number', { opacity: 1, duration: 0.3 }, at('slow'))` instead of `enter` or `pop`. Everything else still comes with its word.
- In comedy, show the odd situation, not the joke.
- Look at it without sound: `snap <project> 0.5`. Is it clear what this is about?
- A quiet or dark opening on purpose is fine too.

## Common Mistakes

- `pop('#hook-number', 2.4)` → `pop('#hook-number', at('slow'))`: seconds drift as soon as the voice is made. Tie motion to words.
- A long movement on the last word of a scene → the scene ends about half a second after it, so the movement is cut off or has to rush. Give the action a sentence that goes on after its word, a scene of its own, or `(pause 1)` under the sentence.
- `at(word)` with a variable → `at('slow')` as plain text, so `build` can check that the word exists.
- `color: #EB5A2C` → `color: var(--accent-1)`: with colour codes the video cannot change theme.
- `id="number"` → `id="hook-number"`: ids and classes start with `<scene id>-`, except the class `clip`. `build` rejects the rest.
- `id="hook-card"`, `hook-picture`, `hook-subtitle` → `hook-my-card`: the video type uses these ids itself. `build` names the ones that are taken.
- `:nth-of-type` → an id: counting goes wrong as soon as an element is added.
- A `<video>` without `class="clip"`, `data-start`, `data-duration` and `muted` → HyperFrames needs all four. The complete tag is in `vlow-visuals`.
- CSS `transform` on an element GSAP moves → `x`, `y`, `scale` in `tl`: GSAP overwrites the CSS.
- `Math.random`, `Date.now`, timers, `fetch`, `repeat: -1` → compute from the timeline: every render has to be identical.
- Several `fromTo` on the same property of one element → `tl.to` after the first `fromTo`.
- Editing `index.html`, `compositions/`, `data/` or `assets/gen/` → edit the sources: these are rebuilt every time.
  This also goes for moving a sentence in Studio: the next `build` puts it back. For more silence, write `(pause 0.5)` in the script.
