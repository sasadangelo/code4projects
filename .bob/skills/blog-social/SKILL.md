---
name: blog-social
description: Use when a blog post has been published and the user wants to generate social media content or post it on Twitter/X or Substack — produces a single Twitter/X promotional tweet and a Substack newsletter intro, opens the X composer pre-filled with the tweet, and opens the Substack editor with the intro on the clipboard.
---

# Social Content Generator — Code4Projects

This skill generates platform-specific content for distributing a published blog post. Each platform has a different format, tone, and audience expectation. One source post → two distinct outputs. Neither platform is posted to through an API (X charges for it, Substack has none): the skill prepares each post so that publishing takes a paste and a click (Steps 4 and 5).

**Active channels:** Twitter/X, Substack. LinkedIn, Instagram and Facebook are paused — do not generate content for them unless the user explicitly asks (their guidelines are kept under "Paused channels" at the end of this file).

## Step 1 — Load the source post

Read the post file from `_posts/<filename>.md` using `read_file`.
Extract:

- Title
- Excerpt
- Key sections (H2 headings + opening paragraph of each)
- Code examples (if any — for Twitter)
- Conclusion bullet list
- Internal links to related posts
- Series context (if part of a series)

Also read the `distributed:` flags from `_data/roadmap.yml` to know which channels still need content.

## Step 2 — Generate content for each channel

---

### Twitter / X

**Format:** Single promotional tweet. Hard limit: **280 characters** (including URL and hashtags). Always count characters before outputting — if over 280, cut until under.

Rules:

- Open with the core problem or a surprising insight — no "I wrote an article about…".
- 2–3 short punchy lines covering the main value of the article, using `→` for bullet points.
- URL on its own line (Twitter counts URLs as 23 characters regardless of length — use a shortened URL if provided by the user).
- Max 2 relevant hashtags at the end.
- No numbering (it's a single tweet, not a thread).
- Do NOT add "Follow @code4projects for more." — omit it.
- **Validation step:** count the tweet the way X does with the helper script (URLs count 23, and `→` and emoji count 2):

  ```bash
  python3 .bob/skills/blog-social/tweet_intent.py --check <<'EOF'
  <tweet text>
  EOF
  ```

  If it reports `TOO LONG`, shorten the body lines and check again. Show the reported length next to the tweet.

---

### Substack Newsletter Intro

**Format:** 150–250 words. Opening section of the newsletter issue, not a full summary.

Always output **both** a title and a subtitle before the body text:

```
**Title:** [short, punchy — max 8 words]
**Subtitle:** [one sentence that expands on the title — max 20 words]
```

Rules:

- The title is the Substack issue title — bold, no punctuation at the end.
- The subtitle is the Substack issue subtitle — a single sentence that adds context or the key promise.
- Opens with 1–2 sentences of personal context: why you wrote this, what triggered the idea, or what you were working on when you discovered it.
- Summarises what the reader will learn (3 bullet points, each on its own line starting with `→ `).
- Ends with: "Read the full article here: [title]([url])"
- Tone: more personal and conversational than the blog post itself. This is a letter, not a tutorial.
- Do NOT reproduce the article — tease it.
- Formatting: plain paragraphs separated by blank lines, `**bold**`, `*italic*` and `[text](url)` only — no headings, images or code blocks (Step 5 converts exactly this markup).

---

## Step 3 — Output format

Present both outputs in clearly labelled sections:

```
## Twitter / X
[tweet text]

## Substack Newsletter Intro
**Title:** [title]
**Subtitle:** [subtitle]

[intro text]
```

## Step 4 — Open the tweet in the X composer

Posting through the X API is paid, so the tweet is published with X's free Web Intent: a link that opens the composer with the text already in it. The user reviews it and clicks **Post**; nothing is posted without that click.

If `distributed.twitter` is already `true` for the post, say so and ask before opening the composer again. Otherwise, unless the user asked only for the text, pass the final tweet exactly as shown in Step 3 through stdin with a quoted heredoc (no shell quoting issues, line breaks kept):

```bash
python3 .bob/skills/blog-social/tweet_intent.py --open <<'EOF'
<tweet text>
EOF
```

The script checks the length again, prints the intent URL, and opens it in the default browser. If it exits with `TOO LONG`, nothing is opened: shorten the tweet and run it again. If the browser does not open, give the user the printed URL to open by hand.

Then ask the user to confirm once they have clicked Post (they may have edited the text in the composer; that is fine).

## Step 5 — Open the Substack editor with the intro on the clipboard

Substack has no public API for publishing posts, so the intro goes into a new post by paste. Run this only after the user has finished with the X composer (Step 4), because it replaces the clipboard.

If `distributed.substack` is already `true` for the post, say so and ask before preparing it again. Otherwise, unless the user asked only for the text, pass the intro exactly as shown in Step 3 — including the `**Title:**` and `**Subtitle:**` lines — through stdin with a quoted heredoc:

```bash
python3 .bob/skills/blog-social/substack_draft.py --open <<'EOF'
**Title:** <title>
**Subtitle:** <subtitle>

<intro text>
EOF
```

The script (macOS only) copies the body to the clipboard as formatted text (paragraphs, bullet list, bold, links), prints the title and subtitle, and opens the editor of a new post on `code4projects.substack.com`. Tell the user to:

1. Type or paste the title and subtitle into their fields (show them again in the reply so they can be copied).
2. Click into the body and paste (Cmd+V).
3. Check the preview, then Publish — or schedule it with Substack's own scheduler.

If the editor does not open on a new post, the user can create one from the Substack dashboard; the body is still on the clipboard. Then ask the user to confirm once the post is published or scheduled.

## Step 6 — Update distribution flags

Ask the user which channels were actually posted (do not assume all were; for Twitter/X and Substack, only after the confirmations in Steps 4 and 5), then update `distributed:` flags in `_data/roadmap.yml` using `apply_diff`. Leave the `linkedin`, `instagram` and `facebook` flags untouched while those channels are paused.

## Rules

- Each output must be self-contained — a reader seeing only that platform post must understand the value without reading the other.
- Never start any post with "I wrote an article" or "Check out my new post".
- Never post on X or Substack through an API, an unofficial library, or by automating the browser: prepare the post with `tweet_intent.py` or `substack_draft.py` and let the user click Post or Publish.
- The blog URL format is: `https://code4projects.org/<slug>/`
- Substack: the newsletter is at `https://code4projects.substack.com`.

## Paused channels

LinkedIn, Instagram and Facebook are paused. To reactivate one, move its section back into Step 2, add it to the Step 3 output format, and add it back to `ACTIVE_CHANNELS` in `.bob/skills/blog-calendar/roadmap.py`.

### LinkedIn Post (paused)

**Format:** 150–300 words. Single flowing post, not a thread.

Rules:

- Open with a 1–2 line hook (problem or surprising insight). No "Excited to share…".
- 2–3 short paragraphs covering the main insight of the article.
- Bullet list of 3–5 key takeaways (use `→` not `-`).
- Closing line: "Full article in the comments 👇" (LinkedIn suppresses external links in posts).
- 3–5 relevant hashtags at the very end.
- Tone: professional but direct. Same voice as the blog — no LinkedIn-speak ("thrilled", "humbled", "passionate about").

---

### Instagram Caption (paused)

**Format:** 100–150 words + hashtag block.

Rules:

- Open with a 1-sentence hook strong enough to stop the scroll.
- 3–4 short paragraphs (1–2 sentences each). White space is essential.
- End with: "Link in bio 🔗"
- Hashtag block (separate from caption with a line break): 15–20 hashtags mixing broad (`#docker`, `#programming`) and niche (`#containerization`, `#devops`).
- No code snippets — describe the concept, don't show code.
- Emojis: 1–2 per paragraph maximum, only if they add meaning.

---

### Facebook Post (paused)

**Format:** 80–150 words. Conversational.

Rules:

- Slightly warmer tone than LinkedIn — this is a community, not a professional network.
- Open with a question or relatable problem statement.
- 2–3 short paragraphs.
- Direct link to the post (Facebook shows a preview card automatically).
- End with a question to invite comments (e.g. "Have you tried this? What was your experience?").
- 2–3 hashtags maximum.
