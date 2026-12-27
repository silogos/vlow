---
name: vlow-series
description: "Keep characters, places, voices, music and look the same in every episode of a series, and start a new episode with them already in place. Use when the user wants a series, a recurring character, host or mascot, another episode, a sequel, or a new video with the same people, place or voices as an earlier one."
---

# Series: the same cast in every episode

A series is a folder with what every episode shares: the settings, the files that draw the cast and the place, and notes on who they are.
Starting an episode copies all of it into a new project, so the work that is left is a new script and new scenes.

It works for anything that returns: two people in an alley, a mascot, a presenter, or only an opening, a sound and a set of colours.

## Quick Start

```bash
python3 studio.py series cafe from=first-day                     # start a series from an episode; lists files that look shared
python3 studio.py series cafe from=first-day blender/barista.py assets/sfx/bell.wav   # bring files into it
python3 studio.py new rainy-day series=cafe "title=Rainy day"     # a new episode, with everything in place
python3 studio.py series cafe                                     # what is shared, and which episodes differ
```

Start a series **from an episode the user likes**, not before one: only then is it known which look, voices and jokes work.
The only change to that episode is `"series": "<name>"` in its `video.json`; its picture and sound stay as they are.
When the user plans a series from the first day, make episode one as a normal project, with each character and the place in a file of its own.

```
videos/series/<name>/
  series.md      who, where, what happened. You write this
  video.json     the settings every episode starts with
  ...            shared files, at the same path as in a project: blender/, scenes/parts/, assets/
```

## 1. Choose what to share

| Shared by every episode | Belongs to one episode |
| --- | --- |
| settings: type, theme, size, language, voices, music | the title, the script |
| files that draw a character or the place | scenes, and clips made for them |
| a prop or sound that returns | a prop or sound for one joke |
| an opening or closing (`scenes/parts/`), a logo | the thumbnail and the texts for uploading |

`series <name> from=<project>` lists candidates. Read them before you choose; a file used by two scenes may still belong to one episode.
What belongs to a returning character comes along, also when one scene used it: their sound, their bag, their way of walking.
Scenes that contain a character's drawing code cannot be shared. Move that code to its own file first, and check that the episode still looks the same.

Something that should return but does not exist yet, such as a drawing the user mentions, is made in an episode first. Share it once the user likes it.

A user's character belongs in the series, not in `skills/`: that folder is for things that suit everybody's videos.

### By the way the cast is made

- **Code** (Blender, Three.js, SVG): one file per character and one for the place. A scene only places and moves them. When a file imports another, share both.
  What someone always holds or wears belongs in their file. Look for lines that several scenes repeat, such as a cup drawn three times: they belong there too.
- **Image or video generator**: a folder such as `cast/` with a reference picture per character, the prompt word for word, and the model and seed if there is one.
  Give the reference picture with every request; a description alone draws a different person each time.
- **Finished pictures**: `assets/avatar/`, `assets/visual/<name>.png`. Every scene can use them under the same name.

### Voices

The voice settings come along, with `speakers` and `pronounce`. With `voice=recordings` the studio does not know the engine, so write it in `series.md`:
engine, voice, speed and other settings per character, exact enough to get the same voice in a year.
Do not put recordings or samples of a voice in the series. For a cloned voice, write whose it is and that they agreed, not a copy of the sample.

## 2. Write series.md

Somebody who has seen nothing must be able to write the next episode from this file. Take it from the finished script and pictures, not from imagination,
and let the user correct it: they know who these people are.

- **For, asks, ends with, never**: one line each. The frame that makes it one series.
- **Cast.** Looks: what must not change, such as clothes, hair, colour and size. Character: what this person wants, and how that sounds. Quote two real lines.
  A series without people has a cast too: the drawings, colours and sizes that make it recognisable. Describe those, or remove the section.
- **Place and camera.** Where, what time of day, the usual shots, who stands on which side. The scene files and a `snap` show it; do not leave it open.
- **Episodes.** One row each: what happened, the jokes, facts and examples that are used up, and what stays true afterwards.

Weak: "The barista: funny, friendly."
Better: "The barista: never admits a mistake, explains it as the house style. Short, calm sentences. 'It is not cold, it is patient.'"

## 3. Make an episode

1. Read `series.md` and the last two scripts. Ask the user for the subject, or find one with `vlow-ideas`.
2. `new <episode> series=<name>`. One value may differ, such as `format=landscape`.
3. Write the script, with the `For:` line of `series.md` at the top as `// For: ...`. The frame stays, the rest is new:

   | Keep | Change every time |
   | --- | --- |
   | who they are and how they talk | the subject, the question, the jokes or facts |
   | the shape: how it opens, how it ends | the first sentence and first picture |
   | the place, the sides, the voices | what goes wrong, what the ending shows |
   | a returning character's habit | what they do with it: the dog that stole the cake does not steal the bread now |

   Then hold every joke, expression, fact and event of the new script against the Episodes table. Whatever is in it, also in other words
   or with another object, is used up: replace it. The viewer who knows the series notices this first.

   A suggestion after an episode that did far better than the others: keep its form for a few more, each with a new subject, before trying another form. `vlow-results` shows which one it was.

4. **It must work for somebody who has never seen the series.** Most people meet it in the middle. Nothing may need an earlier episode to be understood;
   a nod to an earlier one is an extra for those who know it. A fresh reader (`vlow-first-viewer`) shows whether that worked. Do not give them `series.md`.
5. Make the scenes. An older scene is a good start for how the cast is placed, but its **times are wrong here**: take new ones from `words`.
6. Before the user looks, put a `snap` of this episode next to one of an earlier episode. Compare face, clothes, colours, size and side.
7. When the user approves the episode, add its row to `series.md`.

## 4. Change the cast

Every episode has its own copy, so a finished one never changes by itself.

- **For this episode only**, such as a raincoat: change the copy in the episode, and do not bring it back.
- **From now on**: change it in the episode, look at it, then `series <name> from=<episode> <file>`. The version before goes to `videos/.old/`. Update `series.md` too.
- **An episode that is not finished yet** gets the change with `series <name> to=<episode> <file>`. Clips made from that file are made again,
  which can take long or cost money: tell the user first. Leave published episodes alone.
- **A setting**, such as a theme or voice: edit `video.json` in the series. It counts for new episodes only; use `config` for an existing one.

## Common Mistakes

- A new character that is "almost" the old one → the file was described or redrawn instead of shared. Use the shared file or reference picture.
- Episode two tells the joke of episode one with another object → a habit may return, a joke may not. Compare line by line with the Episodes table.
- Only fans understand it → an earlier episode is needed. Let a fresh reader go through it.
- Mouths and movements do not match the words → times were copied from an older scene. Take them from `words`.
- `No module named ...` in Blender → a shared file imports one that is not shared. `series <name> from=<project>` names it.
- `series.md` says "funny, kind" → nobody can write a line from that. Quote what they say.
- Everything is shared "to be safe" → each episode carries files it does not use, and the next writer cannot see what matters.
- `videos/series/<name>/` is used as a path in a scene → a video cannot read outside its own folder. Use the copy in the episode.

## See Also

`vlow-studio` for the workflow of an episode, `vlow-ideas` for subjects, `vlow-first-viewer` for the check, `vlow-tools` for voices and picture tools,
`vlow-thumbnail` for one thumbnail style in a channel, `vlow-blender` and `vlow-threejs` for characters made with code.
