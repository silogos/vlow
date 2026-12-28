---
name: vlow-posting
description: Prepare everything that goes with a video when it is uploaded - titles, descriptions, captions, hashtags, sources, chapters, a subtitle file and the AI label - for YouTube, Shorts, Instagram Reels, TikTok or another platform. Use when the user wants to upload, post or publish a video, or asks for a title, description, caption, hashtags or an .srt file.
---

# vlow-posting

Turns a finished script into the texts that go with the upload. Everything lands in `videos/<name>/upload/`: `post.md` with the texts and
`subtitles.<language>.srt`. The user uploads. Never post, schedule or sign in anywhere without being asked to, and show the exact text first.
Preparing an upload is not a request to render: if there is no MP4 yet, say so and ask whether to make it.

## Quick Start

```bash
python3 studio.py posting coffee
```
1. The first time, this writes the subtitle file and an empty `post.md` with the platforms that fit the video. The user named platforms?
   Keep only those: delete the other headings, or add the missing one. Otherwise keep what is there and do not ask.
2. Read all of `script.txt`, the `//` notes too, and look at `thumbnail.png` if there is one.
3. Fill in `post.md`. Keep its headings: the command reads them.
4. Run the command again. It counts characters and hashtags and names what must be fixed. Do not count yourself.
5. Show the user the texts, the title you recommend with two alternatives, and what they must decide (see "Before posting").

## post.md

```markdown
# YouTube
## Title
## Description

# Instagram Reels
## Caption

# TikTok
## Caption

# Before posting
- [ ] what the user has to do or decide
```
Under each heading comes only the text to copy, no remarks. For another platform, add a heading with its name and a `## Caption`.
Alternative titles go in your message, not in the file. If the file already has texts, change only what the user asked for.

## Writing the texts

Write in the language and tone of the video. Say nothing the script does not say: no new numbers, promises or reasons. If the `//` notes name a
simplification that could mislead, keep it out of the title and mention it in the description.

**Title.** One line that makes the right person want the answer.
- The first words carry it: lists cut off long titles. Put the subject there, in words people really use.
- Ask the question or name the surprise. Do not give the whole answer, and do not promise more than the video shows.
- It works together with the thumbnail: the same idea, other words.
- The title in `video.json` is often only a label for the screen. Use it as a start, not as the answer.

**Description (YouTube).** In this order, with an empty line between the parts:
1. One or two sentences that say what the video answers, starting with the subject. Only this part shows before "more".
2. What the video covers, two to four short lines. Not the script again.
3. Sources: name and link of each one from the `//` notes. A source noted without a full link stays a name,
   also when the note has only a domain: never make up an address. Leave out private notes, such as "not checked" or who the video is for, but tell the user.
4. Credits for music, pictures or voices whose licence asks for it.
5. Hashtags, on the last line.

For a Short, parts 1, 3 and 5 are enough. A comedy description follows the caption rule below: it does not list the jokes.

**Caption (Reels, TikTok).** The first line has to work alone, because the rest is folded away. Then one to three short lines that add something the video
does not say aloud, such as the source by name or a detail from the notes. End with one thing to do: a question people can answer from their own life, or nothing.
For comedy, set up the situation and stop before the joke: the best line belongs to the video. Do not explain it.

**Not the same text everywhere.** People on each platform arrive differently. Rewrite the first line and the ending; the facts stay the same.

**Hashtags.** Three to five: the subject, a narrower subject, the audience or the kind of video. Specific and true. None for luck, such as `#fyp` or `#viral`.

**The hour, and more hashtags.** A suggestion: do not spend long on them. If the user asks for the best hour, propose one at which their viewers are awake, and say that it is a guess.
The time is usually better spent on the title, the first second and the next video.

**Sounds like a person.** Short sentences. No row of emoji, no "Did you know", "In this video we will", "After watching this", "Don't forget to like", or praise for the video itself.

**Chapters.** Only for YouTube, and useful from about three minutes. One line each, `00:00 Name`. Take the times from `python3 studio.py words <project>`.
The first is `00:00`, there are at least three, and each lasts 10 seconds or more.

## Limits

| Platform | Title | Text | Hashtags | Links |
| --- | --- | --- | --- | --- |
| YouTube | 100 | 5,000 | above 60 all are ignored; three show next to the title | work in the description once the channel has [advanced features](https://support.google.com/youtube/answer/9891124) |
| YouTube Shorts | 100 | 5,000 | same | cannot be clicked: give the source by name too. If the upload refuses the text, take the addresses out, say what to search for, and put the link on the channel profile |
| Instagram Reels | - | 2,200 | 5 | cannot be clicked |
| TikTok | - | 2,200 for posts made through other programs; more in the app | 5 | cannot be clicked |

Checked December 2026. From the platforms: YouTube [texts](https://support.google.com/youtube/answer/57407), [hashtags](https://support.google.com/youtube/answer/6390658),
[chapters](https://support.google.com/youtube/answer/9884579) and [links](https://support.google.com/youtube/answer/13748639), Instagram [hashtags](https://help.instagram.com/351460621611097),
TikTok [text](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post). From news and guides only: Instagram's 2,200, TikTok's 5 hashtags, links in captions.
Limits change. When a platform refuses a text, believe the platform and correct `LIMITS` in `vlow-studio/scripts/kit/posting.py` and this table.

## Subtitle file

`subtitles.<language>.srt` holds what is said and when. It follows the voice, so run the command again after every change to the script or the voice.
The command always makes it and overwrites it, whatever the platforms. Correct a word in `script.txt`, not here.
- YouTube: Subtitles → add the language → Upload file → With timing. It helps people who do not hear the video, search, and translation.
- Reels and TikTok: not needed. The subtitles are already part of the picture.
- A second language: copy the file to `subtitles.en.srt`, translate only the lines of text, and keep the numbers and times. Each subtitle stays at two short lines.

## AI label

Platforms want to know when something realistic was made with AI. Look at what this video really used:

- **Voice:** `"voice"` in `video.json`. `edge`, `say` and `elevenlabs` are made by a computer. `recordings` can be a person or any voice engine: ask, do not assume.
  An engine that sounds like a person counts as realistic, also for a cartoon character. You cannot hear it? Say so and recommend the label.
- **Pictures:** realistic pictures or clips from a generator. Drawings, diagrams and cartoon-like 3D are not realistic.

| Platform | Label needed for | Not needed for |
| --- | --- | --- |
| YouTube | realistic things that did not happen, or realistic people and places made or changed with AI | clearly drawn or animated content; a voice-over with a clone of your own voice |
| Instagram | realistic pictures, video, or **realistic-sounding audio** made with AI. Without it, the reel is no longer recommended | cartoon-like or drawn pictures, small edits |
| TikTok | realistic images, audio or video made with AI | content without AI; a false label is not allowed either |

So a drawn video with a natural-sounding AI voice needs the label on Instagram and TikTok, and usually not on YouTube. This is how the rules read, not legal advice:
tell the user what the video used and what you recommend, and let them decide. Never write that no AI was used when it was.
Rules: [YouTube](https://support.google.com/youtube/answer/14328491), [Instagram](https://help.instagram.com/761121959519495), [TikTok](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content).

## Before posting

Fill the last part of `post.md` with what is true for this video, and nothing else:

- the final MP4 is rendered and watched to the end (`renders/` is empty until the user asks for `render`)
- the voice may be published. The built-in macOS voices (`say`) may not: Apple's macOS licence allows them for personal, non-commercial use only.
  Then the voice has to be made again with another engine first, and `posting` run again. For other engines, check their licence or plan
- the AI label, per platform, with the reason
- the thumbnail: chosen before posting, because a Reels cover cannot be changed afterwards (skill `vlow-thumbnail`)
- the subtitle file, on YouTube
- claims the notes call "not checked", and music, faces or voices that need permission

## Common Mistakes

| Symptom | Fix |
| --- | --- |
| The title repeats the thumbnail | Same idea, other words |
| The caption gives the joke away | Set up the situation, stop before the best line |
| The description retells the script | Say what the viewer gets, then sources |
| A number or reason that is not in the script | Take it out |
| The same caption on Reels and TikTok | Rewrite the first line and the ending |
| `character(s) too long` | Cut the middle, keep the first line and the sources |
| `times from the estimate` | There is no voice yet, or the script changed. Run `voice`, then `posting` again |
| Two lines of subtitles on YouTube | The picture already has them. Viewers can switch the uploaded ones off; keep the file |
| `post.md` counts a platform as empty | The heading was changed. Use `# Name`, then `## Title`, `## Description` or `## Caption` |

## See Also

- `vlow-thumbnail`: the thumbnail or cover, made together with the title
- `vlow-ideas`: titles while choosing the idea, and the sources in the `//` notes
- `vlow-studio`: rendering the MP4
