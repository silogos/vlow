# VLOW

**Tell your AI agent what your video is about. It writes, speaks, draws and animates it.**

VLOW is a video studio that an AI agent works in for you. You talk, the agent does the work, you watch and say what to change.
Pictures move exactly when their word is spoken. Change a sentence, and the video follows.

It makes videos from words: drawings, animation, 3D, and your own photos or clips where you want them. It does not cut or edit the videos you filmed.

![Two kinds of video made with VLOW](docs/types.jpg)
*Left: a video that explains something. Right: a video that shows a product.*

## Start

You need an AI agent that can work with files on your computer, such as Claude Code, Codex, Cursor or Gemini CLI. An ordinary chat on a website or phone is not enough.
Change the last line to your own subject, and send it this:

```
Download https://github.com/silogos/vlow to my computer, read its AGENTS.md, and check what is still missing.
Tell me where the folder is, so I can open it again next time.
Then help me make a 30 second video about why coffee wakes you up.
```

The agent asks before it installs anything. Next time, open that folder in your agent and just say what you want.

## What to say

Use your own words, in your own language. Some examples:

| You want | Say |
| --- | --- |
| An idea | "I make videos for new parents. Give me three ideas." |
| A video | "Explain in 45 seconds how a rainbow is made, for children." |
| A video from your text | "Turn this text into a video: ..." |
| An honest opinion | "Read my script like somebody who knows nothing about it. Is it clear?" |
| Another look | "Use my brand colours, #FACC15 and #1D4ED8." or "Make it look like a newspaper." |
| Another size | "Make a wide copy for YouTube, and keep the tall one." |
| Your own photos | "Use these photos of our bread, and put our logo at the end." |
| Your voice | "I will record the voice myself. Tell me what to say." |
| Another voice | "Use another voice, calm and a bit lower." |
| 3D | "Show the engine in 3D and open it up." |
| A change | "At second 12 the text is too small, and the ending is too fast." |
| The next episode | "Make another one with the same characters." |
| A thumbnail | "Give me three ideas for the thumbnail." |
| To upload it | "Write the caption and hashtags for Instagram, and a title and description for YouTube." |
| To know what works | "My channel is @name. What should I make next?" |
| The finished file | "It is good. Make the MP4." |

A good first message says **what it is about, who it is for, how long it is and where you will post it**. Leave something out, and the agent asks or suggests it.

## What you can choose

- **The kind of video.** Explain one thing, show a product, tell a story with pictures that fill the screen, or let two people talk. Need something else? "Make a new kind of video for quotes."
- **The look.** Pick a theme, or ask for your own colours and fonts.

  ![Eight themes: the same video in eight looks](docs/themes.jpg)
- **The size.** Say where you will post it, and the agent picks the size.

  ![Four sizes, from tall to wide](docs/formats.jpg)
  *From left to right: 9:16 for Reels, Shorts and TikTok, 4:5 for the Instagram feed, 1:1 square, 16:9 for YouTube.*
- **The voice, sounds, music and pictures.** Use what is included, a tool you already have, or your own files.

## What happens

1. The agent asks a few short questions and suggests an answer to each.
2. It writes the script and checks the facts. **You approve it.**
3. It animates the scenes one by one and shows them to you.
4. When you like them, it adds the voice, sounds and music.
5. You watch in your browser and say what to change, as often as you like.
6. When you say so, it makes the video file and tells you where it is. You upload it yourself.

Something goes wrong or looks odd? Tell the agent what you see, in your own words. Finding out why is its job.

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
- **Start with [AGENTS.md](AGENTS.md).** It has the setup, the rules, the structure and the commands. Then read [skills/vlow-studio/SKILL.md](skills/vlow-studio/SKILL.md), and the skill in `skills/` that fits the request.
- **You do:** run every command, write and edit every file, check facts, look at the pictures yourself, and report in the user's own language and words.
- **The user decides:** the idea, the script, the look, what may cost money, what gets installed, and when the video file is made.
- **Tools are free to choose.** Those included are examples. Your own voice, image, video or 3D tools are just as welcome.

## License

[MIT](LICENSE). The included Three.js is MIT too ([its license](skills/vlow-threejs/lib/LICENSE)). HyperFrames, voices and other tools have licenses of their own.
