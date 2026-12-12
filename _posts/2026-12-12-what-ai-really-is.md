---
layout: post
title: "What AI Really Is: From the 1950s to ChatGPT"
seo_title: "What AI Really Is: A Beginner's Introduction"
post_series_id: generative-and-agentic-ai
date: 2026-12-12
author: sasadangelo
slug: what-ai-really-is
image: /assets/img/what-ai-really-is-hero.svg
excerpt: "A beginner's introduction to artificial intelligence: seventy years of history, the 2017 turning point, and where ChatGPT fits in the bigger picture."
categories:
  - "Artificial Intelligence"
---

![What AI Really Is: From the 1950s to ChatGPT]({{ site.baseurl }}/assets/img/what-ai-really-is-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

Everybody talks about artificial intelligence, and most explanations fall into two camps. Some are written for researchers and start with equations. Others are written for headlines and promise that machines will soon think like us, or replace us. If you have always wanted to understand what AI is and how it works, but never knew where to start, neither camp helps.

I first gave this material as a talk to my team, colleagues with very different backgrounds, many of whom had never written a line of machine learning code. The questions they asked shaped this series.

When was AI born? Is ChatGPT "the" AI? How can a program learn anything? What is inside a model? None of these questions needs mathematics to answer, and none of the answers in this series uses more than a straight line.

This first article sets the scene. It shows that AI is not something invented last year, but the result of seventy years of research. It explains why one paper published in 2017 split that history into a "before" and an "after". And it draws the map that most people are missing: what we call AI today is only one small region of a much larger field.

You should read this article if:

- you use ChatGPT or similar tools but have no idea how they came to exist;
- you hear terms like machine learning, deep learning, and generative AI and cannot tell how they relate;
- you want a solid starting point before reading anything more technical about AI.

## AI Is Older Than You Think

When I opened the talk, I asked the audience to guess the year AI was born. Most answers were between 2010 and 2022. The real answer is older than most of the people in the room.

### The Question: Can Machines Think?

In 1950, the British mathematician Alan Turing published a paper called [*Computing Machinery and Intelligence*](https://doi.org/10.1093/mind/LIX.236.433). It opens with a question that still sounds modern: "Can machines think?" Turing found the question too vague to answer, so he replaced it with a test he called the *imitation game*, known today as the Turing test. A person chats, through written messages, with a human and a machine. If the person cannot reliably tell which is which, the machine has passed.

Seven years before, in 1943, Warren McCulloch and Walter Pitts had already described a mathematical model of a brain cell, the first *artificial neuron*. It was a simple idea: a unit that receives signals, adds them up, and fires if the total is high enough. Keep it in mind, because the neuron is the building block of every model you will meet in this series.

### The Name: Dartmouth, 1956

The field got its name in the summer of 1956, at a workshop held at Dartmouth College in the United States. The [proposal](http://jmc.stanford.edu/articles/dartmouth/dartmouth.pdf) for that workshop, written by John McCarthy together with Marvin Minsky, Nathaniel Rochester, and Claude Shannon, used the term *artificial intelligence* for the first time. McCarthy later gave this [definition](http://jmc.stanford.edu/artificial-intelligence/what-is-ai/index.html):

> It is the science and engineering of making intelligent machines, especially intelligent computer programs.

Notice what the definition does not say. It does not say that the machine must work like a brain, or that it must use any particular technique. AI is defined by the goal, not by the method, and this will matter when we draw the map later in this article.

### Hopes, Winters, and Comebacks

The next sixty years were not a steady climb. They were a series of booms and busts that historians call *AI winters*:

- **1958, the perceptron.** Frank Rosenblatt built a machine that could learn to recognize simple shapes by adjusting its own internal numbers. The press announced that machines would soon walk, talk, and see.
- **1969–1980, the first winter.** Marvin Minsky and Seymour Papert showed in their book *Perceptrons* how limited a single layer of neurons was: it cannot even learn XOR, a rule as simple as a staircase light controlled by two switches. Results lagged far behind the promises, and in the 1970s governments in the United States and the United Kingdom cut funding.
- **1980s, expert systems.** A different approach took over: instead of learning, programs encoded the knowledge of human experts as thousands of hand-written rules ("if the patient has a fever and a rash, then…"). Companies invested heavily, until the systems proved expensive to build and impossible to maintain. A second winter followed at the end of the decade.
- **1986, backpropagation.** David Rumelhart, Geoffrey Hinton, and Ronald Williams published in *Nature* a [practical method](https://www.nature.com/articles/323533a0) to train networks with several layers of neurons. It is still, in its essence, how every neural network learns today.
- **1997, Deep Blue.** A chess computer called Deep Blue beat the world champion Garry Kasparov 3½–2½ in a six-game match in New York, one year after losing to him. It did not learn anything: it searched about 200 million positions per second and judged them with rules written by programmers and grandmasters.
- **2012, deep learning.** A network called [AlexNet](https://papers.nips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) won the ImageNet image recognition competition by a margin nobody expected, with an error rate about 40% lower than the runner-up. Two ingredients made it possible: huge collections of labeled images, and graphics cards (GPUs) that could do millions of calculations in parallel.
- **2016, AlphaGo.** A [program from DeepMind](https://deepmind.google/research/breakthroughs/alphago/) beat Lee Sedol, one of the strongest players in the world, at the board game Go, a game long considered too intuitive for computers.

By 2016, AI could recognize faces, translate text, and play games at a superhuman level. And yet, it still could not hold a decent conversation.

### What Chess Teaches Us

Chess deserves a closer look, because it is the field where people have lived with superhuman AI the longest. Today's chess engines, such as Stockfish and Leela Chess Zero, are rated above 3,500 points on the lists that compare engines with each other, while the highest rating a human has ever reached is 2,882, by Magnus Carlsen in 2014. The two scales are not measured in exactly the same way, but the gap is so wide that a world champion would be expected to lose almost every game against a modern engine running on a laptop.

And yet, machines did not replace grandmasters. Chess has never been as popular as it is today, and the best players work with engines every day: to prepare their openings, to check their analysis after a game, and to find ideas that no human had considered. Kasparov himself, a year after losing to Deep Blue, promoted *advanced chess*, where a human and a computer play together as a team.

> When a machine becomes better than us at a task, the people who benefit most are the ones who learn to work with it.

Keep this example in mind when you read predictions about AI replacing people. Chess got there first, and what it shows is a partnership.

## 2017: The Watershed

In June 2017, eight researchers at Google published a paper with a confident title: [Attention Is All You Need](https://arxiv.org/abs/1706.03762). It introduced an architecture called the *Transformer*, built on a mechanism called *attention*.

You will see what attention is in the next article. For now, the important part is what it changed.

Before 2017, the best networks for language read a sentence one word at a time, like a person reading through a keyhole. They were slow to train and tended to forget the beginning of a long sentence by the time they reached the end. Attention lets the network look at all the words of a text at once and decide which ones matter for each other. That made training much faster on modern hardware, and much faster training made it possible to feed networks with a significant part of the text available on the internet.

Almost every AI tool you hear about today is a descendant of that paper. The years that followed read like a countdown:

| **Year** | **Milestone** |
|---|---|
| **2018** | OpenAI releases the first GPT model; Google introduces BERT, which changes how search engines understand queries |
| **2019** | GPT-2, with 1.5 billion parameters, writes paragraphs that look human |
| **2020** | GPT-3, with 175 billion parameters, shows that a single model can perform tasks it was never trained for |
| **2022** | ChatGPT is released on 30 November and, according to analysts' estimates, reaches 100 million users in about two months; LangChain makes it easier to build applications on top of these models |
| **2023** | Meta releases the Llama family of models; llama.cpp and Ollama let anyone run a language model on a laptop |
| **2025** | DeepSeek, a Chinese company, releases R1, a model with open weights that rivals the best commercial ones; on 27 January its chatbot tops the App Store in the United States and Nvidia loses about $590 billion of market value in a single day |

The list keeps growing every month, with names such as Gemini, Claude, Copilot, Mistral, and many others. The details will be out of date by the time you read this. The direction will not: since 2017, the same basic architecture has been made larger, trained on more data, and adapted to more tasks.

> AI was born in the 1950s. What changed in 2017 is the architecture that made today's language models possible.

![Timeline of AI from the first artificial neuron in 1943 to DeepSeek R1 in 2025, with the two AI winters and the 2017 attention paper highlighted]({{ site.baseurl }}/assets/img/what-ai-really-is-timeline.svg){:width="760" height="380" loading="lazy" .responsive_img}
*Seventy years of AI, with the 2017 turning point*

## What We Call AI Today Is Only a Small Part

When people say "AI" today, they almost always mean ChatGPT or a tool like it. That is like saying "vehicle" and meaning only electric scooters. Scooters are vehicles, and very visible ones at the moment, but they are a small part of what moves people around.

AI is better pictured as a set of circles, one inside the other:

![Nested circles: artificial intelligence contains machine learning, which contains deep learning, which contains generative AI, each with everyday examples]({{ site.baseurl }}/assets/img/what-ai-really-is-circles.svg){:width="760" height="430" loading="lazy" .responsive_img}
*Generative AI is the smallest circle, not the whole field*

| **Circle** | **What it is** | **Everyday examples** |
|---|---|---|
| **Artificial intelligence** | Any technique that lets a machine perform tasks we associate with human intelligence | Route planning in your navigator, a chess engine, a spam filter, a chatbot |
| **Machine learning** | AI that learns its behavior from examples instead of following hand-written rules | Spam filters, credit card fraud detection, Netflix and Amazon recommendations |
| **Deep learning** | Machine learning that uses neural networks with many layers | Face recognition on your phone, speech-to-text, automatic translation |
| **Generative AI** | Deep learning that produces new content: text, images, audio, code | ChatGPT, image generators, AI coding assistants |

Each circle contains the next one. All generative AI is deep learning, all deep learning is machine learning, and all machine learning is AI. The opposite is not true:

- A navigator that finds the fastest route is AI, but it does not learn anything: it searches through the possible paths with a clever algorithm. The expert systems of the 1980s were AI too, without any learning.
- A spam filter learns from examples, so it is machine learning, but it usually does not need a deep neural network.
- Face recognition uses deep learning, but it does not generate anything: it recognizes.

Generative AI is the youngest and smallest circle, and the one that gets all the attention. The rest of the field did not disappear when ChatGPT arrived. It still runs most of the AI you use every day without noticing.

## Other Ways to Classify AI

One of the biggest obstacles for anyone approaching AI is that the field is classified in several ways at once, and articles, courses, and news reports mix them freely. The circles above sort AI by *technique*: how it works. Two other classifications are equally common, and each answers a different question.

### By Capability: Narrow, General, and Super AI

The first one asks how broad the abilities of an AI are, and it is the source of most of the fear and hype around the topic.

**Artificial Narrow Intelligence (ANI)** is AI designed for a specific, limited task. Voice assistants such as Siri or Alexa, recommendation systems, search engines, and image classifiers are all narrow AI. They can be extraordinarily good at their task, often better than any human, but they cannot do anything outside it. A model that recognizes tumors in X-ray images cannot plan your holiday.

**Artificial General Intelligence (AGI)** is the hypothetical AI that could understand, learn, and adapt to any intellectual task a human can do, including abstract thinking and reasoning about situations it has never seen. It does not exist today. Researchers do not agree on when it will arrive, or whether it will arrive at all, and they do not even agree on a precise definition.

**Artificial Super Intelligence (ASI)** is a step further: an AI that would surpass the best humans in every field, from science to strategy to creativity. It is the AI of science fiction, and of many debates about the long-term risks of the technology. Like AGI, it does not exist.

Modern language models sit in an awkward place between narrow and general. They are far more general than classic narrow AI: the same model can write an email, summarize a contract, and explain a piece of code. But they still make mistakes no human expert would make, have no memory of their own between conversations, and do not understand the world the way we do. The third article of this series shows why, by looking at what a model really is: a mathematical function that turns numbers into other numbers.

### By Functionality: From Reactive Machines to Self-Awareness

The second one asks what an AI can keep in mind while it works. It was popularized in 2016 by the researcher Arend Hintze in an article for [The Conversation](https://theconversation.com/understanding-the-four-types-of-ai-from-reactive-robots-to-self-aware-beings-67616), and it describes four types, each building on the previous one:

| **Type** | **What it can do** | **Example** | **Exists today?** |
|---|---|---|---|
| **Reactive machines** | React to the current situation, with no memory of the past | Deep Blue evaluating a chess position | Yes |
| **Limited memory** | Use recent observations or a short-term context to decide | Self-driving cars tracking nearby vehicles; a chatbot reading the conversation so far | Yes, most AI in use today |
| **Theory of mind** | Understand that people have beliefs, intentions, and emotions, and adapt to them | Research prototypes only | No |
| **Self-aware AI** | Have a sense of its own existence and state | None | No |

### Putting the Three Together

The three classifications are not alternatives: every AI system has a place in each of them. ChatGPT is generative AI by technique, narrow but unusually broad by capability, and a limited-memory machine by functionality. Deep Blue is AI without machine learning, narrow, and reactive.

| **Classification** | **Question it answers** | **Categories** |
|---|---|---|
| **By technique** | How does it work? | AI, machine learning, deep learning, generative AI |
| **By capability** | How broad are its abilities? | Narrow (ANI), general (AGI), super (ASI) |
| **By functionality** | What can it keep in mind? | Reactive, limited memory, theory of mind, self-aware |

When you read that "AI will soon be general" or "AI already understands emotions", ask which classification the sentence is using. Most confusing claims about AI come from jumping from one to another. Keeping them apart protects you from two opposite mistakes: dismissing these tools as toys, and trusting them as if they were people.

## How This Series Is Structured

This article is the first of a four-part introduction to AI. Each part answers one question, and each one prepares the next:

- **What AI Really Is: From the 1950s to ChatGPT** — this article: the history, the 2017 turning point, and the map of the field.
- **[How Machines Learn: From a Straight Line to a Neural Network]({{ site.baseurl }}/how-machines-learn/)** — how a program learns from examples, what a neuron and a neural network are, why everything becomes numbers, and how we got from simple networks to attention.
- **[What a Large Language Model Is: Foundation Models in Plain English]({{ site.baseurl }}/what-a-large-language-model-is/)** — what is inside a model like the one behind ChatGPT, what "7 billion parameters" means, and why a chatbot seems to remember your conversation.
- **[Choosing and Using an AI Model: Tasks, Characteristics, and Risks]({{ site.baseurl }}/choosing-and-using-an-ai-model/)** — which model to use for which task, why an AI application is mostly ordinary software, and what can go wrong.

After the introduction, the series moves to practice. If you are a developer, you can already follow [Build Your Own LLM Chatbot with Python and LangChain]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-1/), and then the articles on the protocols that let AI agents use tools and collaborate, [MCP]({{ site.baseurl }}/understanding-mcp-the-protocol-for-agent-tool-communication/) and [A2A]({{ site.baseurl }}/understanding-a2a-the-protocol-for-agent-collaboration/).

## Conclusion

AI is a seventy-year-old field, not a recent invention. The 2017 paper on attention did not invent it, but it introduced the architecture behind every language model you use today.

In this article we covered:

- seventy years of AI, from Turing and Dartmouth through the AI winters to Deep Blue, AlexNet, and AlphaGo;
- what chess teaches us about working with machines that are stronger than us;
- why 2017 is the watershed between the AI of the past and today's language models;
- the different ways to classify AI, and why ChatGPT is only one small part of the field.

The [next article]({{ site.baseurl }}/how-machines-learn/) opens the box: starting from a straight line drawn through house prices, it shows how a machine learns from examples, and how that idea grows into a neural network.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
