---
name: vlow-first-viewer
description: Let someone who knows nothing read a video script once, before any voice or animation is made, and compare what they understood with what it was meant to say. Finds a weak opening, unexplained words, missing steps and dull lines while they are still cheap to change. Use when a script is ready for approval, or when the user asks whether a script is clear, boring, too long or good enough.
---

# vlow-first-viewer

Whoever wrote the script knows the answer, so they cannot feel where a viewer gets lost. Here a reader who knows nothing goes through it once and says
what they understood. A sentence costs nothing to change now; later it costs a voice, a scene and a clip.

## Quick Start

```bash
python3 studio.py viewer coffee      # a folder in videos/ or examples/
```
1. Check the facts first. This skill judges whether a script works, not whether it is true. If you cannot check them now, go on, and tell the user which claims are open.
2. The command prints a complete prompt: who the viewer is (`// For:`), the questions for this type of video, and what a viewer gets: the words,
   the second each line starts, and `// Picture:` notes in brackets. All other notes stay hidden.
   If the picture carries the meaning, as in most comedy and films, write those notes first (see below). Without them the reader judges half a video.
3. Give that text, exactly as printed, to a **fresh reader**. Leave out the part under "Not for the reader"; that is for you.
4. Compare the answers with the notes in `script.txt`: `// Question:`, `// Answer:`, `// For:`. If they are missing, take them from what the user told you or ask, and say what you assumed.
5. Decide whether it works. If it does, say so and stop. If not, offer the user at most three changes.

## Who reads

| Reader | How |
| --- | --- |
| A person | The best one. The user sends the script and questions 1 to 4 to somebody who fits `// For:` |
| A fresh agent | A subagent or a new chat, any model. Give it the printed text and nothing else: not the answer, the file, your doubts or this conversation. One reader is enough |
| You | Only if you cannot start a fresh agent. You already know the answer, so questions 1 and 2 prove nothing. Look for unexplained words, missing steps and repeated lines, and tell the user it was not a fresh reading |

An agent plays a viewer; it is not an audience. It finds what is unclear well, and it guesses at what is boring.

## The questions

`viewer` prints them above the script, in English; the reader answers in the language of the video. For a person, translate them.
First one thought per line, in at most ten words. Then, from memory:

| | Standard | Promo | Comedy (`interview`) |
| --- | --- | --- | --- |
| 1 | What was it about? | same | same |
| 2 | What do you know now, and why is it so? | What is offered, for whom, and what would you do now? | Where did you laugh, where only smile, and why? |
| 3 | Where did you lose the thread? | same | same |
| 4 | At which line would you leave? | same | same |
| 5 | Which question stayed open? | What would you want to know before you say yes? | Which joke did you see coming? |
| 6 | Which line would you repeat? | same | same |

A type changes its questions with `ask` in its `type.json`. If one video needs another question, change it in the text you send.

## Reading the answers

**First decide whether it works.** It works when answer 2 says the same as `// Answer:`, with the reason, and the reader stays or leaves only at the last line.
For comedy: they laughed at most of the jokes. For a promo: they can say what is offered and what to do next.

- **It works** → say so, and that it is ready for the next step. Propose nothing. Words they did not know and extra questions are no reason to change it.
  If one small thing is really worth it, name that one and call it optional.
- **It does not** → find the cause here, starting at the top. The first rows matter most.

| The reader | It means | Usual fix |
| --- | --- | --- |
| Explains something else than `// Answer:` in 2 | The main point does not come across | Say it once, in one plain sentence, where the picture shows it |
| Cannot answer the question the video asks, although `// Answer:` has it | A step stands in your notes and is never spoken | Say that step. It comes before every other change |
| Gives the answer without the reason | They remember a claim, not an explanation | Add the missing step, checked against the source |
| Names another subject in 1 than the first line promised | The opening and the rest are two videos | Change the opening, not the rest |
| Loses the thread at a word or number, and 2 is wrong or has a hole there | It was used before it was explained | An everyday word in its place, or a few words that say what it does |
| Leaves in the first two lines | The opening warms up instead of starting | Begin with the moment or the contradiction; cut what comes before |
| Leaves later, or has the same thought twice | Two lines say the same | Cut one |
| Has a question the script raised itself | A promise is open | Answer it, or do not raise it |
| Has a question the script never raised | They got curious | Leave it. It may be the next video: `videos/ideas.md` |
| Cannot do what the video asks (promo) | It is made for somebody else, or a step is missing | Check `// For:` first, then name the first step they can take |
| "I would need to see it" | Not a problem of the words | Write a `// Picture:` note for that scene |

- A misunderstanding is a finding, even from one reader. "Boring" or "too slow" is an opinion: change something only if you can point at the line that causes it, or a second fresh reader stops at the same place.
- Compare what they **say**, not whether they liked it. Leave out praise.
- No scores, percentages or predicted views. Nobody can read those from a script.

## Telling the user

1. **What came across**, in the reader's own words, next to what was meant.
2. **Ready, or at most three changes**, the most important first: the line now, the line you propose, and which answer it comes from.
   Replace, do not add: a proposed line is about as long as the old one. A longer one means cutting something else. Every new fact needs a source.
3. **What must stay**: the line they would repeat.
4. Who read it: a person, a fresh agent, or you.

Then wait: a script the user wrote or has already seen changes only after they agree. Only a draft of your own that they have not seen yet is fixed first; show them the fixed one and say what you changed.

After a change, run `build` for the new length and let a **new** reader read it. Stop after the second round: more rounds wear off what made it special.

If there is already a voice, or finished scenes, say what a change costs: that sentence is spoken again and its scene moves with it.

## Picture notes

Some lines only work with their picture, such as a joke that is shown and not said. Write it under the line, in one sentence:

```
_Must be_|_the cold._
// Picture: a block of ice falls on his head.
```

Note what happens, not what it means. Only this label is shown to the reader; `// a block of ice falls` stays hidden, and `viewer` tells you so.
Notes change nothing in the video, also when it already has a voice. So you may add or label them in a script the user has approved; tell them you did.
If the scenes exist, describe what they show.

## Common Mistakes

- Asking the agent that wrote the script what it thinks of it → it knows the answer. Use a fresh reader.
- Giving the reader `script.txt` → the notes hold the answer. Give the output of `viewer`.
- "Is this script good?" → they say yes. Ask what they understood.
- The reader understood it and you still propose three changes → it is ready. Explaining every new term makes it longer and duller.
- Ten remarks for the user → three at most, tied to an answer.
- Rewriting everything after one reading → change the line that failed and leave the rest.
- Making it safe for everybody → write for `// For:`. A word that viewer uses every day needs no explanation.
- Changing a fact to make it clearer → simplify the words, keep the fact, and note it with `// Simplified:`.

## See Also

- `vlow-ideas`: the question, the answer and the checked facts this skill compares with
- `vlow-type-explainer`, `vlow-type-promo`, `vlow-type-film`, `vlow-type-interview`: how each type tells it
- `vlow-studio`: script format and the length of a script
