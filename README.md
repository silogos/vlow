# VLOW

**Tell your AI agent what your video is about. It writes, speaks, draws and animates it.**

VLOW is a video studio that an AI agent works in for you. You talk, the agent does the work, you watch and say what to change.
Pictures move exactly when their word is spoken. Change a sentence, and the video follows.

It makes videos from words: drawings, animation, 3D, and your own photos or clips where you want them. It does not cut or edit the videos you filmed.

![Two kinds of video made with VLOW](docs/types.jpg)
*Left: a video that explains something. Right: a video that shows a product.*

## See it before it becomes a video

One wrong word should not mean making the whole video again. With VLOW you watch and change everything first. The video file comes last.

**Idea → Script → Preview → Your changes → Video file**

1. **You approve the words.** The agent asks a few short questions, checks the facts and writes the script. Nothing is animated before you like it.
2. **You watch it in your browser.** First the moving pictures, scene by scene, then with voice, sounds and music. There is no video file yet.
3. **You say what to change.** "At second 12 the text is too small." Only that part changes, the rest stays. When a sentence changes, only that sentence is spoken again.
4. **You say when it is done.** Only then does the agent make the video file and tell you where it is. You upload it yourself.

![The preview in the browser: the video above, and below it a timeline with one block for every spoken sentence](docs/preview.jpg)
*The preview. Every spoken sentence is a block of its own, so one can change without the others. You only watch; the agent does the rest.*

Something goes wrong or looks odd? Tell the agent what you see, in your own words. Finding out why is its job.

## Start

You need an AI agent that can work with files on your computer, such as Claude Code, Codex, Cursor or Gemini CLI. An ordinary chat on a website or phone is not enough.
Make a new, empty folder and open it in your agent. Change the last line to your own subject, and send it this:

```
Put https://github.com/silogos/vlow directly into this folder, not into a folder inside it.
Then read its AGENTS.md, and check what is still missing.
Then help me make a 30 second video about why coffee wakes you up.
```

The agent asks before it installs anything. Next time, open the same folder in your agent and just say what you want.
Is there a folder `vlow` inside your folder after all? Then open that one from now on: your agent finds everything by itself only when it starts there.

## 78 ready-made videos

You do not have to start from nothing. VLOW comes with 78 small finished videos.
Name the one you like and say what yours is about. The agent copies it and changes the words and the pictures.
They are only suggestions: if you do not choose one, the agent makes new scenes for your video.

[![A boy dances and waves next to a cat, while the same scene changes from a stick man drawing to 3D cartoon, neon, paper, clay and more](docs/looks.gif)](https://silogos.github.io/vlow/)

**[Watch all 78 of them move](https://silogos.github.io/vlow/)**

There are two kinds:

- **31 looks** decide how it is drawn: stick man, crayon, comic, clay, neon, 3D cartoon, toy blocks, horror by lamplight and more.
- **47 formats** decide what happens: a quiz, a chat story, breaking news, a top three, a receipt, an invitation and more.

Most of them can be combined, and the characters keep acting the same: "A quiz about planets, but in crayon." or "Do that again, but in clay."
Only a few, mostly ghost stories, stay in their own dark looks.

![All 78 ready-made videos with their names](docs/templates.jpg)

**There are no stock pictures in them.** People, rooms, light and shadows are drawn by code while the video plays.
So a face can change on a certain word, and hair, colours and places are easy to change. It looks drawn or modelled, not filmed. For real photos, give the agent yours.

**What is in one of them?** A few small text files. This is the ghost story:

| File | What it holds |
| --- | --- |
| `script.txt` | Four sentences, with their pauses |
| `scenes/` | One small file per sentence: who is there, where the lamp hangs, what moves on which word |
| `scenes/parts/` | What the scenes share: Grandma, the boy, the table and the plates |
| `theme.json`, `video.json` | Colours, letters and settings |
| `template.json` | What it is good for, so the agent knows when to suggest it |

You never have to open these files. The agent does.

## People who are not real

Need somebody in your video, but nobody to film? Describe a person, and the agent makes one in 3D.

![A man and a woman made with VLOW, in six different outfits](docs/people.jpg)
*Two people, six outfits.*

- **You choose who it is:** tall or short, thin or stout, man or woman, skin, hair or hijab, glasses. The face belongs to nobody.
- **You choose the clothes:** 18 outfits to start from, such as a shirt with jeans, batik, a gamis or a leather jacket. Mix them and change the colours.
- **They can move right away.** The skeleton is already inside (3D makers call this *rigged*), down to the fingers. They talk with matching lips, wave, point, look around, laugh or get angry on the word you choose.

Say it like this: "Make a stout man in a batik shirt. Let him wave, then look angry."

The bodies come from GNM Body, a free model by Google. It is one download of 75 MB, and the agent asks you first.
Good to know: they are adults who stand and use their hands. They do not walk or sit by themselves, and very close up you can see that they are not real.

## What to say

Use your own words, in your own language. Some examples:

| You want | Say |
| --- | --- |
| An idea | "I make videos for new parents. Give me three ideas." |
| A video | "Explain in 45 seconds how a rainbow is made, for children." |
| A quick start | "Make a stick man video about my Monday." or "Make a quiz about planets." |
| A video from your text | "Turn this text into a video: ..." |
| An honest opinion | "Read my script like somebody who knows nothing about it. Is it clear?" |
| Another look | "Use my brand colours, #FACC15 and #1D4ED8." or "Make it look like a newspaper." |
| Another size | "Make a wide copy for YouTube, and keep the tall one." |
| Your own photos | "Use these photos of our bread, and put our logo at the end." |
| Your voice | "I will record the voice myself. Tell me what to say." |
| Another voice | "Use another voice, calm and a bit lower." |
| An avatar that speaks | "Let my avatar tell it, with lips that match every word." |
| 3D | "Show the engine in 3D and open it up." |
| A realistic person | "Make a friendly presenter in a green shirt with glasses. Let her wave, then explain." |
| A realistic place | "Build an old wooden house by a pond, early in the morning, with a mountain behind it." |
| A change | "At second 12 the text is too small, and the ending is too fast." |
| The next episode | "Make another one with the same characters." |
| A thumbnail | "Give me three ideas for the thumbnail." |
| To upload it | "Write the caption and hashtags for Instagram, and a title and description for YouTube." |
| To know what works | "My channel is @name. What should I make next?" |
| The finished file | "It is good. Make the MP4." |

A good first message says **what it is about, who it is for, how long it is and where you will post it**. Leave something out, and the agent asks or suggests it.

## What you can choose

- **The kind of video.** Explain one thing, show a product, tell a story with pictures that fill the screen, let two people talk, or tell it as a short cartoon. Need something else? "Make a new kind of video for quotes."
- **A ready-made video.** Start from one of [78 small finished videos](#78-ready-made-videos) and make it yours.
- **The look.** Pick a theme, or ask for your own colours and fonts.

  ![Eight themes: the same video in eight looks](docs/themes.jpg)
- **The size.** Say where you will post it, and the agent picks the size.

  ![Four sizes, from tall to wide](docs/formats.jpg)
  *From left to right: 9:16 for Reels, Shorts and TikTok, 4:5 for the Instagram feed, 1:1 square, 16:9 for YouTube.*
- **The voice, sounds, music and pictures.** Use what is included, a tool you already have, or your own files.

## Good to know

- **Money:** VLOW is free. It has free sounds and music, and a free voice that needs one small install. Your AI agent may cost money. Paid tools are used only after you say yes.
- **Your computer:** made and tested on a Mac. Not tried on Windows yet.
- **Privacy:** your videos stay on your computer. Online tools, such as most AI voices, do receive the text they work on.
- **Using it for your business?** Ask the agent to check that the voice, music and pictures may be used for that.
- **Copying a voice:** only your own, or that of somebody who agreed.
- **Passwords and secret keys:** never paste them into the chat. If a tool needs one, ask the agent where to put it.

## For AI agents

*People can stop reading here.* This part tells your agent what kind of place this is.

You are the one who works here. The person you help may never have used a terminal.

- **What this is:** a workspace for making videos. A plain text script decides what is said and when, each scene is a small web page animated by the words, and HyperFrames turns it into a video.
- **Start with [AGENTS.md](AGENTS.md).** It has the setup, the rules, the structure and the commands. Then read [skills/vlow-studio/SKILL.md](skills/vlow-studio/SKILL.md), and the skill in `skills/` that fits the request. The ready-made videos are in [skills/vlow-templates/SKILL.md](skills/vlow-templates/SKILL.md).
- **Where it goes:** the folder you were opened in should become the VLOW folder itself, with `AGENTS.md` at the top. Is it empty? Clone into `.`, not into a new folder `vlow`. Are there other files in it? Leave them alone, clone into a folder of its own, and tell the user to open that one next time. Many agents find `AGENTS.md` and the skills only in the folder they start in, so suggest a new session there after the first download.
- **You do:** run every command, write and edit every file, check facts, look at the pictures yourself, and report in the user's own language and words.
- **The user decides:** the idea, the script, the look, what may cost money, what gets installed, and when the video file is made.
- **Tools are free to choose.** Those included are examples. Your own voice, image, video or 3D tools are just as welcome.

## License

[MIT](LICENSE). The included Three.js is MIT too ([its license](skills/vlow-threejs/lib/LICENSE)). GNM Body is not included; it is Apache-2.0. HyperFrames, voices and other tools have licenses of their own.
