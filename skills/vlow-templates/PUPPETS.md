# Puppets by lamplight

Part of the skill `vlow-templates`; read `SKILL.md` first.

`lamplit-puppets` is a flat, drawn stick man on a real 3D stage: the people are 2D, the place and the light are 3D. Three things make it look alive, as advice:

- **Lamps that light.** Hang one a little before the hero, so that the face is lit, and one further back. Dark first and lit later is a story of its own: `lantern(..., { on })` with `grey(k, lamp)`.
- **Everybody behind has a job.** Stirring, sweeping, carrying: two or three people, each in their own rhythm and in a gap where the hero does not cover them.
- **The face follows the story.** Calm at first, then `suspicious`, then `shocked`. One change per scene, and together with the body: he throws himself back when he is shocked, and looks up at what he points at.

`night-platform` tells a longer story in the same look: a question, three reasons, how it is made, and what to write below. The scenes follow the blocks of the script (`|`), so it works in every language as long as the number of blocks stays. `SIGN` in `cast.html` is the text on the sign.
The whole video is one shot. `ROUTE` in `cast.html` says where the camera is at the end of every scene, and the next scene goes on from there with the same speed. Change a view there, not in two scenes. `seen(far, x, turn)` is a view of the hero: a wide lens (`LENS`) at the height of his head, a little to the right and turned to the train, so that he stands low in the picture under a lot of roof and the platform looks deep. A long lens straight in front of him makes the same stage flat. What runs on across scenes, such as swinging lamps and steam, uses `T(t)`, the second in the whole video.

The place, its people and their jobs are in `scenes/parts/cast.html`. Build your own place there: a station, a kitchen, an office at night. Every other template with characters can wear `look=puppet` too and gets one lamp by itself. The other way round it does not work, because the lamps and the camera of these templates exist only here.
