---
layout: post
title: "Montaigne: The AI Agent That Runs My Blog from Idea to Publishing"
seo_title: "Montaigne: An AI Agent to Automate Your Blog Workflow"
post_series_id: generative-and-agentic-ai
date: 2026-12-17
author: sasadangelo
medium: true
slug: montaigne-ai-agent-blog-workflow
image: /assets/img/montaigne-ai-agent-blog-workflow-hero.svg
excerpt: "How I run my blog with Montaigne, an AI agent for Claude Code that takes a post from idea to publication and social promotion, while I keep the creative work."
categories:
  - "Artificial Intelligence"
---

![Montaigne: The AI Agent That Runs My Blog from Idea to Publishing]({{ site.baseurl }}/assets/img/montaigne-ai-agent-blog-workflow-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

Writing a post is only a fraction of the work a blog asks for. Before the first line there is an idea to validate, a calendar to keep, sources to read; after the last line there are diagrams to draw, a review, the publication, a mirror on Medium, a newsletter, a post on X. Each step is small, but together they take more time than the writing itself, and they are the reason most blogs slow down and then stop.

I wanted the opposite split: the machine does the repetitive work, and I keep only the part no tool can do for me, which is choosing what to say, giving it my angle, and deciding whether the result says it the way I meant. For this I built **Montaigne**, an AI agent that runs the whole workflow of this blog, from the idea to the social posts that promote it. It is a free, open-source plugin for Claude Code: you can find it on the [Montaigne website](https://sasadangelo.github.io/montaigne/) and in its [GitHub repository](https://github.com/sasadangelo/montaigne).

This article is part of the series *Generative & Agentic AI: From Foundations to Autonomous Platforms*. The series started from [what AI really is]({{ site.baseurl }}/what-ai-really-is/), went through models, chatbots and agents, and the [previous article]({{ site.baseurl }}/understanding-a2a-the-protocol-for-agent-collaboration/) showed how agents collaborate. This one moves to an agentic system I use every day: the one behind this blog.

You should read this article if:

- you own a blog and want to automate its workflow from the idea to publication and promotion;
- you want to reduce your work to the minimum that matters: the message, the creative choices, the review;
- you are curious how an AI agent can handle a real editorial pipeline without taking over your voice.

## Twenty Years of Blogging

Montaigne comes from a long experience with blogs, and most of its design choices come from mistakes I made years ago.

In 2006 I created [disegnoepittura.it](https://www.disegnoepittura.it), a blog about drawing and painting written in Italian. I kept it running until 2014, and it grew to more than 7,000 subscribers between its newsletter and its Facebook page. It still gets decent traffic today, years after its last article.

In 2014 I closed it, and the reason is the lesson that shaped this project: the blog was too small to become a business, and too big to run as a hobby. Every new reader added emails, comments, newsletters and social posts, and all of it ran on my evenings. What I lacked was not ideas or the will to write, but the time for everything around the writing.

## Why Blogging Still Makes Sense

With chatbots answering any question in seconds, it is fair to ask why anybody should still write a blog. My reasons have little to do with traffic:

- **Writing consolidates knowledge.** When I study a topic I think I understand it; when I try to write it down I find out what I do not understand yet. Writing forces me to reason, and reasoning is what turns information into knowledge.
- **It is a learning tool.** Many posts on this blog, from [what AI really is]({{ site.baseurl }}/what-ai-really-is/) to [how attention works]({{ site.baseurl }}/how-attention-works/), started as things I wanted to learn, not as things I already knew.
- **It builds a network.** A post is a way to meet people who work on the same problems: readers who write back, correct me, or suggest the next topic.

> I do not write because I know; I write to find out what I know.

The name Montaigne comes from here. Michel de Montaigne [invented the essay in 1580](https://www.britannica.com/biography/Michel-de-Montaigne): writing in the first person to make sense of what you know. A blog is the same idea, four centuries later.

## The Strategy: One Hub, Many Channels

Before automating a workflow, you need to know where your content goes. My strategy has a center and a ring of channels around it.

![Code4Projects.org at the center as the hub of ideas and projects, surrounded by its channels: Medium, Substack, X, YouTube and GitHub]({{ site.baseurl }}/assets/img/montaigne-ai-agent-blog-workflow-channels.svg){:width="760" height="440" loading="lazy" .responsive_img}
*Code4Projects is the hub; every channel around it points back to it*

At the center is [code4projects.org]({{ site.baseurl }}/), the hub of my ideas and projects. Every article is published here first, and every channel links back here. Around it:

| Channel | Role |
| --- | --- |
| **[Medium](https://medium.com/@sasadangelo)** | A mirror of the articles, with the canonical link pointing back to the blog |
| **[Substack](https://code4projects.substack.com)** | A shorter, more reflective take on each post for newsletter readers |
| **[X](https://twitter.com/code4projects)** | The message in its most immediate and concise form |
| **[YouTube](https://www.youtube.com/channel/UCBntvkFS3phHOFAWNS8_4pg/)** | Video content |
| **[GitHub](https://github.com/sasadangelo)** | The code of the projects the articles talk about |

Each channel has its own format and audience, and adapting the same post to each of them is exactly the kind of repetitive work an agent does well.

## The Workflow: From Idea to Social Media

Every post on this blog goes through the same cycle, and Montaigne has a skill for each automated step. The cycle closes on itself: the reactions to a published post often become the next idea.

![The Montaigne workflow as a circle: idea, calendar, research, writer, illustrator, human review, AI review and publication, social, back to idea; the human review in orange, and orange dots on the steps that take the author's input]({{ site.baseurl }}/assets/img/montaigne-ai-agent-blog-workflow-cycle.svg){:width="760" height="520" loading="lazy" .responsive_img}
*The post cycle: Montaigne runs the steps in blue, I run the review in orange and give my input where the orange dots are*

### Idea

Everything starts with an idea, and the idea is mine. The `idea` skill validates it: it checks the calendar for duplicates and scores the idea from 1 to 3 on five dimensions, including the fit with the blog's identity and audience, the value for the reader, and my authority on the topic. Then it recommends approving, transforming or rejecting it. An idea that does not suit the blog's target is better rejected before writing a line than after.

### Calendar

An approved idea enters the roadmap, the editorial calendar of the blog, and waits there until its turn comes. When it does, the `planner` skill turns it into a blueprint: the outline, the front matter, the series placement, the brief for the hero image. The `calendar` skill keeps track of where each post is: idea, planned, draft, published, and on which channels it was distributed.

### Research

The research does not start from the web, it starts from me. Before searching, the `research` skill asks for my point of view on the topic: the angle I want to take, my first-hand experience, the links and notes I already have. Then a subagent, the `researcher`, uses that input to steer the search: it fetches my links, looks for the most authoritative articles on the topic, both those that support my angle and those that challenge it, and keeps the best five. It writes a research bundle with my notes, the reference articles, the data with their sources, and the gaps that other articles leave open. The research grows around my ideas, it does not replace them.

### Writer

The `writer` skill writes the complete draft, combining my notes with the research bundle. It follows the blog's style guide: the voice, the structure of the sections, the front matter, the closing block. The style guide is not a generic template: Montaigne derived it from the posts I had already written.

### Illustrator

The `illustrator` skill adds the hero image and the diagrams that explain what the text alone cannot. There is a limit worth knowing: Claude draws vector images, in SVG, by writing their code. Architecture diagrams, flows, timelines and comparisons come out well; photos, screenshots and any other raster image must come from outside, from me.

### Human Review

At this point I step in. I read the draft and check whether it says what I wanted to say, the way I wanted to say it. If it does not, I ask for changes: a section to rewrite, an example from my own experience to add, a point to sharpen. This is the most important step in the cycle, and it stays human.

### AI Review and Publication

Then the `review` skill audits the draft against precise policies: the style guide, the rules of the platform, the sources of every number, the links, the alt text of the images. It produces a prioritised list of fixes and a quality score out of 100, applies the fixes I approve, and publishes the post by moving it from the drafts to the published posts and updating the calendar.

### Social

Finally, the `social` skill writes one piece of content for each channel enabled in the blog's profile, a short post for X, an introduction for Substack, and opens each one ready for me to publish. The `medium-mirror` skill prepares the page that Medium imports. Nothing is posted through an API: [X's API is paid, and Substack has no publishing API for individuals](https://github.com/sasadangelo/montaigne/blob/main/docs/guide.md#7-promoting-a-post), so the last click is mine.

## Not Everything Is AI

It would be easy to read the previous section as "the AI writes the blog". It does not. Montaigne automates the repetitive work, but the human steps are the ones that decide the quality of the result:

- **The idea.** What to write about, and from which angle, is my choice.
- **The planning.** Posts follow a standard schedule, but when one must come out on a different day, because of an event, a series or simply my time, I decide it.
- **The review.** I read every draft before the AI review and before publication, and I ask for the changes that make it mine. Only then does the post go live.

> The AI does the work around the writing; the author decides what the writing says.

This split is what makes the workflow sustainable. On disegnoepittura.it I did everything by hand and ran out of time; here the time I have goes into the only parts that need me.

## Why Jekyll

At the moment Montaigne supports blogs built with [Jekyll](https://jekyllrb.com), the static site generator this blog runs on. The choice is not accidental:

- **Posts are Markdown files.** Claude Code, and other AI coding assistants like IBM Bob, work on files in a repository. A Jekyll blog is a folder of Markdown files with YAML front matter, so the agent can read, write and review posts with the same tools it uses for code, without an API or a database in between.
- **The site is fast.** Jekyll generates plain HTML at build time: there is no server-side code to run when a reader opens a page.
- **Hosting is free.** [GitHub Pages](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/about-github-pages-and-jekyll) has built-in support for Jekyll, so a blog can be deployed from its repository at no cost.
- **It is widespread.** Jekyll is one of the most established static site generators, with a large community of themes and plugins.

Other platforms are planned, and the plugin is designed to add them: each platform has its own guide in the repository, separate from the skills.

## Onboarding

Montaigne knows how to run a blog, but not *your* blog. The onboarding teaches it. You install the plugin in your blog's repository and run two commands:

```shell
claude plugin marketplace add sasadangelo/montaigne
claude plugin install montaigne@montaigne --scope project
```

- `--scope project` enables the plugin for this repository only, and shares the setting with your collaborators.

Then, in Claude Code, from the blog's repository:

```text
/montaigne:onboarding
```

The onboarding reads your `_config.yml` and your posts, and asks you to confirm or correct what it found: the blog's title and description, the target audience, the language of the posts, the author's bio and expertise, the categories, the channels you use. It writes the answers to a profile file, `.montaigne/profile.yml`, and derives a style guide from your posts, `.montaigne/style.md`. Every skill reads these two files, so the same plugin writes in your voice on your blog and in mine on this one:

```yaml
blog:
  title: "Code4Projects"
  url: "https://code4projects.org"
  language: en
  audience: "Developers and technical professionals: practitioner to practitioner."

channels:
  medium:    { enabled: true, mirror: true }
  substack:  { enabled: true }
  twitter:   { enabled: true, handle: "code4projects" }
  linkedin:  { enabled: false }
```

After the onboarding, the pipeline starts with an idea:

```text
/montaigne:idea a post about <topic>
```

## Learn More

This article gives the big picture. The [Montaigne website](https://sasadangelo.github.io/montaigne/) has the rest:

- the [user guide](https://github.com/sasadangelo/montaigne/blob/main/docs/guide.md), with the setup, the profile, the style guide and the channels;
- the [post pipeline](https://github.com/sasadangelo/montaigne/blob/main/docs/pipeline.md), with every step in detail and what each skill reads and writes;
- the [development guide](https://github.com/sasadangelo/montaigne/blob/main/docs/development.md), for those who want to contribute, add a platform or a channel.

The code is on [GitHub](https://github.com/sasadangelo/montaigne) under the MIT license: issues, ideas and pull requests are welcome.

## Conclusion

A blog dies more often from the work around the writing than from a lack of ideas. Montaigne takes that work off my hands: it validates ideas, keeps the calendar, researches, drafts, illustrates, reviews, publishes and prepares the promotion on every channel, while I keep the idea, the planning decisions and the review. It is the tool I would have needed in 2014.

In this article we covered:

- why I started blogging in 2006 and why I closed my first blog in 2014;
- why blogging still makes sense: consolidating knowledge, learning and building a network;
- the hub-and-channels strategy of Code4Projects;
- the workflow from idea to social media, and where the human stays in the loop;
- why Montaigne supports Jekyll, and how the onboarding adapts it to a blog.

If you run a Jekyll blog, try the onboarding on it, and let me know how it goes. The [next article]({{ site.baseurl }}/pheidippides-ai-running-coach/) closes the series *Generative & Agentic AI* with another agent I use every day: Pheidippides, an AI running coach.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
