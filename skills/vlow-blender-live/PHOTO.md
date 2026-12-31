# Like a photo

Part of the skill `vlow-blender-live`; read `SKILL.md` first.

## Like a photo: `photo()`

Every picture becomes the average of several, each taken at a slightly different moment, place in the lens and place of the sun. That gives motion blur, a blurred background, soft shadows and smooth edges. It works for every scene of `vlow-threejs`, also without a model.

| Setting | Meaning |
| --- | --- |
| `samples` | 4 to 8 while working, 24 to 32 for the final video. Change the number, then `build` |
| `opening` | Blurred background. Start with the distance of the subject divided by 200; 0 is sharp everywhere |
| `focus` | What stays sharp: `() => m.where('Lamp')`. Without it, the point the camera looks at |
| `sky` | Light from the whole sky with soft shadows under things, 0.8 to 1.5. Lower `ambient` in `setup()` to about 0.35 |
| `shutter`, `cuts` | Length of the motion blur in frames, and the seconds where the camera jumps, so nothing blurs across a cut |
| `tone` | `neutral` for theme colours, `photo` for bright outdoor light, `none` to change nothing |
| `exposure`, `contrast`, `saturation`, `bloom`, `grain`, `vignette`, `softness` | The finish. Small numbers |

## Rooms

Light indoors comes from lamps, not from the sun. `lamp()` takes the watts, place and size from Blender as they are:

```js
setup({ sky: null, sun: 0.25, ambient: 0.3 });
lamp([0.1, 0.3, 2.5], { power: 95, color: '#ffdfad', size: 0.3 });
lamp([0, 2.4, 1.3], { power: 16, shadow: false });    // small and far from people: no shadow, much faster
photo({ samples: 4, sky: 0.35, exposure: 1.15 });
reflections(0.12);
```
- **Export floor, walls and ceiling as their own part** and turn its shadow off: `m.part('shell').traverse((n) => { n.castShadow = false; })` inside `animate`. Otherwise the ceiling keeps the light of `sky` out.
- **Looks like fog, and nothing stands on the floor?** `reflections()` and `ambient` light everything without shadow. Indoors a third to a half of the outdoor numbers is enough.
- Each lamp with a shadow is drawn in its turn, one per sample. With few samples a large lamp shows separate edges on the wall; they melt together in the final video. Give at least two samples per lamp.
