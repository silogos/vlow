---
name: vlow-thumbnail
description: Make the thumbnail or cover of a video - one picture, a few words, the right size for YouTube, Shorts, Reels or TikTok - with any image tool or drawn in the video's own theme. Use when the user asks for a thumbnail, cover or preview picture, wants one thumbnail style for a whole channel, or shows example thumbnails and wants that style.
---

# vlow-thumbnail

A thumbnail is one still picture that makes the right person stop and want the answer. It is seen small, for a moment, next to many others.
What counts for the studio is one file: `videos/<name>/thumbnail.png` (or `.jpg`, `.webp`). Any tool may make it.

## Quick Start

1. Read `script.txt` and the title. Write down the question the video answers and the most surprising thing the viewer **sees** in it.
2. Offer three ideas (see "The offer") and recommend one. If the user leaves the choice to you, still write down three, make the best one, and
   name the other two in one line at the end. Skip the offer if they already said what they want.
3. Make the picture with one of the three ways below and save it as `thumbnail.png`.
4. Look at the image itself, also at the size of a phone list. Fix what cannot be read, then show it to the user.

## What makes a good one

The title and the thumbnail are read together, so they share the work: the title names the subject, the thumbnail shows what words cannot.

1. **One subject, large.** A person, animal, object or place that exists outside the video fills a third to a half of the picture. Everything else is
   smaller or gone. A chart, a diagram, a list or bare words make a slide, not a thumbnail: nobody can see what the video is about.
   The subject is who or what the video is **about**: a baby for a video about babies, not the avatar that presents it.
2. **One situation.** Something is happening or is wrong: too big, broken, empty, in the wrong place, two things that do not match.
   A person who has not read the title should still be able to say what is going on.
3. **Few words, or none.** Usually two to four, in at most three lines. They add to the title and never repeat it: a number, a contrast, a doubt.
   One word or number gets the accent colour. Write them in the language of the video.
   If the user gave the words, use them exactly: no rewording, no translation. If the script does not support them, use them and say so, with a better version.
4. **A place for the words.** Decide the empty area before making the picture. Words never cross a face, a hand or the subject.
5. **Strong light against dark.** The subject stands out from the background, and so do the words. Check it in grey if in doubt.
6. **True.** The video shows what the thumbnail promises, and every number on it is in the script with its source.
   YouTube removes thumbnails that make viewers expect something that is not in the video.

Drop what is lost when small: borders, small icons, a second subject, a logo in the corner, a fake play button or video length.

### From the script to a picture

Take the picture from what the video says, not from its general subject. "Money" gives coins, like everyone else's. The script gives something of its own.

| The video... | Show |
| --- | --- |
| compares two things | the two real things side by side, one far larger, fuller or more tired than the other; never two bars |
| explains a cause | who or what it happens to, at the moment it happens |
| corrects a belief | the belief, visibly going wrong |
| has one striking number | the thing it counts, large, with the number as the only words |
| teaches a skill | the finished result, close up |
| tells a story | the person at the hardest moment |
| presents a product | the product doing its one job |

### The offer

Give three ideas that differ in the **picture**, not only in the words. Each has all four parts, so the user can choose without asking back:

- **Picture:** what is seen, how large, where.
- **Words:** the exact words, with the accent word marked, or "none".
- **With the title:** what the two say together.
- **Made with:** the way and the tool, and whether it costs money.

Say in one sentence which one you recommend and why, and ask only which one to make. A plain "make a thumbnail" gets this offer too.

## Three ways to make it

Look at what is at hand first: your own image tool, a connector, a program, a photo from the user. No way is better by itself.

### 1. Any image tool

A generator, a design program, a 3D render or a photo. Save the result as `thumbnail.png` at the size under "Size".

For a generator, describe the picture in this order: the subject and what it does, the place, the camera distance, the drawing or photo style, the
colours, which area stays empty for the words, and what must not appear (text, logos, watermarks, borders).
Ask for a picture **without words**, then put the words on with way 2. Generators misspell, and words set later can be corrected.
Look at hands, faces and objects in the result before using it. Paid tools need the user's approval.

### 2. Drawn by the studio

```bash
python3 studio.py thumbnail coffee
```
The first time this writes `videos/coffee/thumbnail.html` with only the title in it, as a starting point, and draws that. Replace what is in the file and run
the command again: it becomes `thumbnail.png`, in the colours and fonts of the video's theme, at the size of the video, twice as sharp.
The picture before it is kept as `.cache/thumbnail-previous.png`.

`thumbnail.html` is a piece of HTML like a scene, without animation: a `<style>`, then elements with `position: absolute`.
- One unit is one pixel of the video, such as 1920×1080. `python3 studio.py config coffee` shows the size.
- Colours are the theme's: `var(--background)`, `var(--text)`, `var(--text-2)`, `var(--accent-1)`, `var(--accent-1-text)`, `var(--accent-2)` and the others.
  A channel with its own thumbnail style uses that style's colour codes and font instead, also when the video has another theme.
  Fonts that come with HyperFrames, such as Inter, Outfit, Montserrat or Poppins, work by name.
- A picture is `<img src="assets/visual/name.png" alt="">`, or any other file in `assets/`. Save it in the project first. Links to the internet and `{{...}}` do not work.
- Drawings are inline `<svg>`. Words are HTML text, so they stay sharp and editable.

To draw a subject without an image tool, choose something with a clear outline: a cup, a clock, a cot, a phone, a door. Build it from five to ten large shapes,
the biggest first, with either flat colours or one thick line everywhere. Show what is happening with one detail: a crack, steam, an open eye, a missing piece.
Look at the result after each round. If someone could not name the object from the drawing alone, simplify it or choose another object.
People and animals are the hardest. Show only the face or the eyes, large, or use an image tool or a photo for them.

A picture with words on it:
```html
<style>
  #thumbnail-picture { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
  #thumbnail-shade { position: absolute; inset: 0; background: linear-gradient(90deg, var(--background) 25%, transparent 65%); }
  #thumbnail-text { position: absolute; left: 90px; top: 250px; width: 900px; font-weight: 900; font-size: 210px; line-height: 1; letter-spacing: -0.03em; }
  #thumbnail-text b { color: var(--accent-1-text); }
</style>
<img id="thumbnail-picture" src="assets/visual/cover.png" alt="">
<div id="thumbnail-shade"></div>
<div id="thumbnail-text">First line<br><b>key word</b></div>
```
The shade makes the side with the words calm. For a tall cover, turn it to `0deg` and put the words above or below the subject.

### 3. A frame of the video

Quick, and always true to the video. `python3 studio.py snap coffee 4.5` saves the picture at that second; it prints where.
A frame is made for moving pictures, with subtitles and small details, so it is often too busy. Use it as the picture in way 2, or as a last resort.

## Size

| Where | Size | Keep free or central |
| --- | --- | --- |
| YouTube video | 3840×2160 (16:9), at least 640 wide | bottom right corner: the video's length covers it |
| YouTube Shorts | 2160×3840 (9:16), at least 640 high | top and bottom |
| Instagram Reels | 1080×1920; Instagram recommends 420×654 (1:1.55) | the middle 3:4, 240 to 1680 px from the top: the profile grid cuts off the rest |
| TikTok | 1080×1920 | the middle 3:4; the title sits near the bottom |

- YouTube takes JPG or PNG up to 50 MB. Uploading your own needs a verified account. A 16:9 picture on a vertical video is replaced in many places.
- A Reels cover cannot be changed after posting, says Instagram's help page. Choose it before posting.
- Checked December 2026. YouTube: https://support.google.com/youtube/answer/72431 and its thumbnail policy https://support.google.com/youtube/answer/9229980 .
  Reels cover: https://help.instagram.com/1038071743007909 . The 3:4 grid and the TikTok row come from other guides, not from the platforms. Look again if it matters.
- Another size than the video's: make it with way 1. Do not offer extra sizes unasked.

## Check it

`thumbnail` also saves `.cache/thumbnail-check.png`, when FFmpeg is there. Look at it after every change, the last one too. It shows the picture with a red box, and a copy as small as in a list.
- Wide or square: nothing important **in** the red corner.
- Tall: everything important **inside** the red box.
- Small copy: read every word and name the subject. If you hesitate, make the subject and the words larger or remove something.

For a picture from another tool, look at it at about 240 pixels wide (136 for a tall one). Then compare it with the title: does it add something?

## One style for a channel

Viewers recognise a channel by what stays the same. When the user wants that, write it once in `videos/thumbnail-style.md`. If the file exists, read it before
each new thumbnail. Use exact values, such as colour codes, font, line thickness and positions, and name the `thumbnail.html` to copy as a start:

- **Stays the same:** where the subject and the words go, font and weight, the colours and what the accent is for, background, drawing or photo style, mood.
- **Changes every time:** the subject, what it does, the place, the words.
- **Never:** what does not belong in this style.

### From examples the user shows

Look at three to five examples together, not one by one. For each item in the list above, note what they **share**; what appears in only one is content, not style.
Write the style down in plain words such as "one figure cut off at the waist on the left, thick uneven outlines, empty pale background".
Take the arrangement and the mood, not the pictures: no copied character, drawing, wording, logo or channel name, and no "in the style of" a living artist.
Make one test with a subject that is not in the examples, show it, then fix the style file until the user agrees.
If the user wants a finished result at once, their thumbnail is the test.

## People, brands and rights

- A real person's face: only the user's own, or with that person's agreement. Never make someone appear to say or do what they did not.
- A brand's logo or product look: only when the video is really about it, and never so that it seems to come from the brand.
- Photos found on the internet belong to someone. Use the user's own, free-licensed ones with the licence noted, or make one.

## Common Mistakes

| Symptom | Fix |
| --- | --- |
| The words repeat the title | Keep only what the title does not say, or use no words |
| Looks good large, unreadable small | Fewer words, larger; one subject; look at the small copy again |
| Looks like every other video about this | Take the picture from the script, not from the subject |
| Looks like a slide: bars, boxes, labels, only words | Show the person or thing the video is about, large, and keep the chart for the video |
| The generator misspelled a word | Make the picture without words and set them in `thumbnail.html` |
| A number on it is not in the video | Take it off, or use the number from the script |
| Important part missing in the profile grid | Move it inside the red box |
| `there is no thumbnail.html to draw` | `thumbnail.png` came from another tool. To draw one instead, move that file away first |
| `uses assets/..., which does not exist` | Save the picture at that path inside the project |

## See Also

- `vlow-ideas`: the title and the unexpected answer that the thumbnail builds on
- `vlow-visuals`: line drawings and pictures, `vlow-blender` and `vlow-threejs`: 3D pictures
- `vlow-tools`: image tools, your own or built-in, and paid ones
- `vlow-themes`: colours and fonts
