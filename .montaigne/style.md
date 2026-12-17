# Style Guide — Code4Projects

The writer, review, planner and social skills follow this guide for every post. It was
distilled from the post corpus; where older and recent posts differ, it follows the recent
ones. Annotated examples are in `style-reference.md`.

## 1. Pillars

| Pillar | What it means | How to apply it |
| --- | --- | --- |
| **1. Problem-first opening** | Every post starts with the pain point the reader already feels, not with abstract definitions. | The first paragraph states the specific problem or goal. No opening with history, theory or author biography. |
| **2. Series architecture and cross-linking** | Content is organised in intentional multi-part series with explicit navigation. | `post_series_id` in the front matter. Link back to the previous article in the introduction; close by pointing to the next one. |
| **3. Hands-on with real examples** | Posts teach by doing: every concept is demonstrated with a working example from a real project. | 5–12 code blocks per technical post. Complete, runnable snippets over fragments. Link to the source repository. "Good / Avoid" comparisons where relevant. |
| **4. Visual clarity** | Every post has a hero image plus at least one diagram that replaces prose the reader would otherwise have to imagine. | `image:` in the front matter. Architecture diagrams for concepts, screenshots for step-by-step tutorials, SVG charts where data is compared. |
| **5. Hierarchical structure with a conclusion** | Headings form a scannable skeleton; the conclusion distils what was learned and bridges to the next step. | H2 for major sections, H3 for sub-sections, H4 only when genuinely distinct. Every post ends with `## Conclusion`. |
| **6. Consistent front matter** | Every post declares its intent, audience and series in a uniform way. | The fields in section 6, always. |

## 2. Voice

- **First person singular, direct.** "I" for personal experience or opinion. "We" only in
  walk-throughs where the reader follows along ("let's put it together").
- **Practitioner to practitioner.** The author is a 30+ year software professional writing for
  fellow developers, not for managers or for people who have never opened a terminal.
- **Confident, never arrogant.** State facts plainly ("A container is …"). No hedging filler
  ("it might be worth noting that…").
- **No editorial fluff.** Never open with "Great!", "Sure!" or complimentary padding.

## 3. Tone

- **Technical and precise.** Every claim is grounded. When a concept has a common
  misconception, name and correct it ("isolation is not the same as security").
- **Warm but focused.** Light use of rhetorical questions ("But here's the challenge: how do
  these agents communicate?") to pull the reader forward. Do not overdo it.
- **Analogy first.** Abstract concepts are introduced through a concrete, real-world analogy
  (trip planning → multi-agent systems; HTTP → A2A), simple and resolved in the same paragraph.
- **No corporate jargon.** No "leverage", "synergy", "empower teams to deliver continuous value".
  Plain verbs.

## 4. Structure

```
## Introduction
  - 1–3 short paragraphs: the problem or context, why the reader should care, who should read it.
  - Optional "You should read this article if:" bullet list (3 items, no more).
  - In a series: an explicit link back to the previous article.

## [Body sections, H2 / H3]
  - Lead each major section with 1–2 sentences of context.
  - H3 for sub-concepts within a section.
  - Tables for comparisons (Docker vs Podman, A2A vs MCP).
  - Code blocks with a language tag.
  - Blockquotes (>) for key take-aways or one-line summaries.

## [Optional: "Putting It All Together" or "X in Action"]
  - A worked example that brings the section material together.

## Conclusion
  - "In this article we covered:" and a bullet list (past tense).
  - One sentence or paragraph bridging to the next article in the series.

---
[closing block]
```

## 5. Post template

The layout prints the title and the date: **no H1 and no date line in the body**. The post
starts with the hero image.

```markdown
---
layout: post
title: "<Title in Title Case>"
seo_title: "<Shorter title for search results>"   # optional, when the title is long
post_series_id: <series-id>                         # only for series posts
date: YYYY-MM-DD
author: sasadangelo
slug: <slug>
image: /assets/img/<slug>-hero.svg
excerpt: "<1–2 sentences, 150–200 characters, a value proposition, no markdown>"
categories:
  - "<Category>"
---

![<Title>]({{ site.baseurl }}/assets/img/<slug>-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

<problem → why it matters → who should read it → link to the previous article>

You should read this article if:

- <item>;
- <item>;
- <item>.

## <Section>

![<Descriptive alt text>]({{ site.baseurl }}/assets/img/<slug>-<concept>.svg){:width="760" height="<H>" loading="lazy" .responsive_img}
*<One-line caption>*

## Conclusion

<One-paragraph summary.>

In this article we covered:

- <takeaway>;
- <takeaway>.

The [next article]({{ site.baseurl }}/<next-slug>/) <one-sentence bridge>.

---

<closing block from the profile, word for word>
```

`medium: true` is added after `author:` by the review skill when the post is published (it
generates the Medium edition).

## 6. Front matter

| Field | Required | Rule |
| --- | --- | --- |
| `layout` | yes | `post` |
| `title` | yes | Title Case, quoted |
| `seo_title` | no | Shorter title for search results, when `title` is long |
| `post_series_id` | series posts | Identical across the series; the series is listed in `_data/post_sidebar.yml` |
| `date` | yes | `YYYY-MM-DD`, same as the file name |
| `author` | yes | `sasadangelo` |
| `slug` | yes | kebab-case, no trailing slash |
| `image` | yes | `/assets/img/…`; SVG for diagrams, PNG or WebP for photos |
| `excerpt` | yes | 1–2 sentences, 150–200 characters, no markdown, a value proposition |
| `categories` | yes | Exact values from the profile's categories |

## 7. Formatting

**Headings**
- No H1 in the body. H2 for major sections, H3 for sub-sections. Never skip a level.

**Lists**
- Bullets with `-`, not `*`; 1–2 lines per item; at most one level of nesting.
- Numbered lists only for sequential steps or ordered principles.

**Code**
- A language tag on every block: `python`, `shell`, `yaml`, `dockerfile`, `json`, `html`.
- Shell commands use `shell`, not `bash`.
- Inline code for file names, commands, flags, class and function names, configuration keys.
- After a command with 2 or more flags, explain each flag in a bullet list.

**Links**
- Internal: `{{ site.baseurl }}/slug/`, never the hard-coded domain.
- External: always with descriptive text, never a bare URL.

**Images**
- Hero image: `{:width="760" height="400" .responsive_img}`.
- Inline diagrams: `{:width="760" height="<H>" loading="lazy" .responsive_img}`, followed by a
  one-line italic caption.
- Alt text is descriptive, never decorative.

**Tables and quotes**
- A Markdown table for any comparison of 2 or more options: first column the property (bold),
  other columns the options.
- Blockquotes only for a one-line concept to remember, simulated input/output, or a literal
  quote from a spec or document.
- No table of contents: the blog does not use them.

## 8. Series

- Part 1 has a "How This Series Is Structured" section listing all planned articles; only part 1.
- Every part opens by referencing the previous article and closes by bridging to the next.
- `post_series_id` is identical across the series, and `_data/post_sidebar.yml` has an entry for
  it (`post_series_id`, `post_series_title`, and a `post_series` list of `name` and `link`).

## 9. Length

- Typical post: 800–2 500 words. Longer is fine when the content demands it; never pad.
- Each section is complete and self-contained; never truncate a technical explanation to stay
  short.

## 10. What to avoid

- Sentences starting with "Basically", "Simply", "Just", "Obviously".
- "In this article, we will…" and "Today we are going to…" as openers.
- "In conclusion, it is important to note that…".
- Disclaimers that are not genuinely relevant.
- Passive voice as the default: active voice throughout.
- Emojis in the body text (only in the closing block).
- Corporate HR-speak, especially in conclusions ("unleash the true potential").
