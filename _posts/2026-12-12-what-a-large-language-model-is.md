---
layout: post
title: "What a Large Language Model Is: Foundation Models in Plain English"
seo_title: "What a Large Language Model Is, in Plain English"
post_series_id: generative-and-agentic-ai
date: 2026-12-12
author: sasadangelo
slug: what-a-large-language-model-is
image: /assets/img/what-a-large-language-model-is-hero.svg
excerpt: "What is inside a large language model, explained without math: foundation models, tokens, parameters, quantization, and why a chatbot seems to remember."
categories:
  - "Artificial Intelligence"
sitemap:
  lastmod: 2026-12-28
---

![What a Large Language Model Is: Foundation Models in Plain English]({{ site.baseurl }}/assets/img/what-a-large-language-model-is-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

When you chat with ChatGPT, it is easy to imagine a mind on the other side that listens, remembers, and thinks. What is really there is a file full of numbers and a program that multiplies them.

The [previous article]({{ site.baseurl }}/how-machines-learn/) closed with a book turned into training data by asking a network to predict the next word. This one shows what you get when you take that idea to an enormous scale: a large language model, or LLM.

You should read this article if:

- you use AI chatbots and want to know what really happens when you press Enter;
- you hear terms like foundation model, tokens, parameters, or quantization and want a plain explanation;
- you are about to work on a project that uses an LLM and want the right mental model before you start.

## From One Model per Problem to a Common Base

Until a few years ago, every language problem needed its own model: one to detect angry customer emails, another to translate them, a third to extract dates from contracts. Each was a separate project, with its own labeled data, its own training, and its own team.

Large language models changed this. In 2021, researchers at Stanford named the new approach in a [long report](https://arxiv.org/abs/2108.07258): *foundation models*, trained once, at enormous cost, on a huge amount of general data, and then adapted to many tasks at a fraction of that cost.

![Before foundation models, three tasks each need a full pipeline of data curation, labeling, model design, training, validation, and deployment; after, one foundation model trained once with self-supervision is adapted to each task with a small labeled set and fine-tuning]({{ site.baseurl }}/assets/img/what-a-large-language-model-is-foundation.svg){:width="760" height="440" loading="lazy" .responsive_img}
*Before: one pipeline per task. After: one base, many light adaptations*

It works like medical school: every doctor gets the same broad foundation, and only then specializes. Building an AI application today starts from a model that already knows language, and adds only the *delta* of your domain: a well-written **prompt**, **retrieval-augmented generation** (RAG), which gives the model your documents together with the question, or **fine-tuning**, which continues its training on a small set of your examples.

> A foundation model gives you the common base; your application adds only what is specific to your domain.

## A Model Is a Function

Strip away the chat interface, and a language model does one thing: it receives a piece of text and computes, for every word it knows, how likely that word is to come next. Give it

> The aliens come from another

and it might answer that the next word is *planet* with 97% probability, *galaxy* with 2%, and so on down a very long list. That is all. A language model is a mathematical function: numbers go in, numbers come out.

So where do whole answers come from? From a loop around the function. The program picks a likely word, *planet*, appends it to the text, and calls the function again with "The aliens come from another planet". Then again, and again, one word at a time, until the model produces a special "end" marker. Every answer you have ever read from a chatbot was written this way, one piece at a time, which is also why the text appears on your screen word by word.

![The input text goes into the language model, which returns probabilities for the next token; the program picks planet, appends it, and calls the model again]({{ site.baseurl }}/assets/img/what-a-large-language-model-is-generation-loop.svg){:width="760" height="380" loading="lazy" .responsive_img}
*A model predicts one token; a loop writes the answer*

The program does not always pick the most likely word. A setting called *temperature* controls how adventurous it is: at low temperature it almost always takes the top choice, and answers are predictable; at higher temperature it sometimes takes less likely words, and answers become more varied and more creative, and also more likely to go wrong.

## Why a Chatbot Seems to Remember

If the model is a function, it has no memory. Call it twice with the same input and it starts from scratch both times. So how does ChatGPT remember that you told it your name three messages ago?

It does not. The application around it does. Every time you send a message, the chatbot application sends the model the *whole conversation so far*, not only your new message:

```text
User: Hi, my name is Anna.
AI: Hello Anna! How can I help you?
User: Who wrote Robinson Crusoe?
AI: Robinson Crusoe was written by Daniel Defoe in 1719.
User: What is my name?
```

The model reads all of it, as a single text, and predicts what comes next: "Your name is Anna." It looks like memory. It is a longer input.

![Three chatbot turns sending one, three, and five messages to a stateless language model, with the conversation growing toward the context window limit]({{ site.baseurl }}/assets/img/what-a-large-language-model-is-chatbot-memory.svg){:width="760" height="420" loading="lazy" .responsive_img}
*The application resends the conversation; the model remembers nothing*

This has two practical consequences you will meet sooner or later:

- **The context window.** A model can only read a limited amount of text at a time, called its *context*. When a conversation grows longer than that, the application must drop or summarize the oldest messages, and the model "forgets" them.
- **Cost and speed.** Every message resends the whole history, so long conversations get slower and, with paid services, more expensive.

If you are a developer, this is exactly what you build by hand in [the second part of the LangChain chatbot series]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-2/), where the chatbot's memory is a list of messages that the application keeps and sends along with each question.

## From Text to Numbers: Tokens and Embeddings

In the previous article I said that a network only understands numbers, and that the simplest way to turn text into numbers is to give every word an index. Real models do it in two steps.

**The tokenizer** cuts the text into pieces called *tokens*. Tokens are often whole words, but longer or rarer words are split into parts: *tokenization* becomes *token* and *ization*. This keeps the vocabulary manageable, from tens of thousands to over a hundred thousand tokens depending on the model, and lets the model handle words it has never seen. As a rule of thumb, in English a token is about three quarters of a word. You can watch a real tokenizer at work on [OpenAI's tokenizer page](https://platform.openai.com/tokenizer). Every limit and every price of a language model is measured in tokens, not in words.

**The embedding** turns each token into a list of numbers, a *vector*, often with thousands of numbers. These vectors are learned during training, and they end up capturing meaning: tokens used in similar ways get similar vectors. *King* and *queen* end up close to each other, and far from *bicycle*. Attention then works on these vectors, letting each token look at the others and adjust its own numbers based on the context. That is how *bank* ends up with different numbers in "river bank" and in "bank account".

## What "7 Billion Parameters" Means

Model names often end with a number: Llama 7B, Mistral 7B, Llama 70B. The B stands for billions, and the number counts the **parameters**: the weights and biases of the network, the same kind of numbers as the `a` and `b` of the house price line in the previous article. A 7B model has seven billion of them, all set during training.

Andrej Karpathy, in his excellent one-hour [Intro to Large Language Models](https://www.youtube.com/watch?v=zjkBMFhNj_g), sums up an open model in two parts: the parameters, and a program that runs them. His example, Llama 2 70B, is a 140 GB file of parameters next to about 500 lines of C.

Today, on [Hugging Face](https://huggingface.co/), a model is usually a folder: large files with the weights, often split into parts such as `model-00001-of-00004.safetensors`, and small ones such as `tokenizer.json`, with the tokenizer's vocabulary, and `config.json`, with the shape of the network. Programs such as llama.cpp and Ollama often use a single file in the [GGUF format](https://huggingface.co/docs/hub/gguf), which packs the weights together with that information. Either way, you download files, and the files *are* the model.

How large are the weights? Each parameter is stored as a number, and the size depends on how many bits each number uses:

| **Precision** | **Bits per parameter** | **Size of a 7B model** |
|---|---|---|
| **Full (16-bit)** | 16 | about 14 GB |
| **8-bit** | 8 | about 7 GB |
| **4-bit** | 4 | about 3.5–4 GB |
| **2-bit** | 2 | about 2 GB |

Reducing the bits per parameter is called **quantization**. It works like saving a photo as a JPEG with higher compression: the file gets much smaller, the picture stays recognizable, and only at extreme levels do you start to see the damage. A 4-bit model is usually a little less accurate than the original, and fits in the memory of an ordinary laptop.

This is what made local AI possible. In February 2023, Meta released its Llama models to researchers, and the weights soon spread across the internet. A few weeks later, a developer named Georgi Gerganov published [llama.cpp](https://github.com/ggml-org/llama.cpp), a program that ran a quantized Llama on a laptop without a powerful graphics card. Tools such as [Ollama](https://www.ollama.com/) then made it a one-line command, and Hugging Face became the place where thousands of models are shared, much as GitHub is for code.

## Inside the Model: Encoder and Decoder

The original Transformer of 2017 was built for translation, and it had two halves.

Suppose you want to translate "Hello World" into Italian:

- The **encoder** reads the whole English sentence. Its tokens are turned into embeddings, attention lets each token look at all the others, and the result is a set of numbers that represents the *meaning* of the sentence.
- The **decoder** writes the Italian sentence one token at a time. To choose each new token, it looks at the encoder's representation of the English sentence and at the Italian tokens it has already written. It writes *Ciao*, then, looking at *Hello World* and at *Ciao*, it writes *Mondo*, then the end marker.

Researchers soon discovered that each half is useful on its own:

| | **Encoder only** | **Encoder and decoder** | **Decoder only** |
|---|---|---|---|
| **What it does** | Reads and understands text | Turns one text into another | Continues a text, one token at a time |
| **Good at** | Classifying, searching, finding similar texts | Translating, summarizing | Chatting, writing, answering, coding |
| **Famous example** | BERT (Google, 2018) | The original Transformer, T5 | GPT, Llama, the models behind ChatGPT |

![Encoder-decoder translator turning Hello World into Ciao Mondo, next to a decoder-only chat model that predicts the next token from the question and the answer so far]({{ site.baseurl }}/assets/img/what-a-large-language-model-is-encoder-decoder.svg){:width="760" height="440" loading="lazy" .responsive_img}
*A translator uses both halves; a chat model keeps only the decoder*

The models behind ChatGPT and most chatbots are **decoder-only**. They have no separate reading phase: your question is the beginning of a text, and the model continues it. Translation, summaries, and answers all become the same task, predicting what comes next, which is exactly the task you saw on *Robinson Crusoe*.

## Base Models and Chat Models

There is one last piece that explains why ChatGPT answers your questions instead of rambling. A model trained only to predict the next word on internet text is called a **base model**. Ask it "What is the capital of France?" and it might continue with "What is the capital of Germany? What is the capital of Spain?", because on the internet questions often appear in lists. It is not wrong: it continues the text in a plausible way.

To get an assistant, the base model is trained further, in two more phases:

1. **Instruction tuning.** The model is trained on many examples of questions paired with good answers, often written by people. It learns the shape of a helpful reply.
2. **Learning from human feedback.** People compare different answers and mark the better one, and the model is adjusted to prefer answers like those. This is where it learns to be polite, to refuse harmful requests, and to say "I'm not sure".

The result is an **instruct** or **chat** model. When you download a model, the name usually tells you which kind it is, though each maker uses its own word: *Llama-3-8B* is a base model and *Llama-3-8B-Instruct* is the version tuned to follow instructions and chat; Llama 2 called it *Llama-2-7b-chat*, and Google's Gemma adds *-it*. For almost any application, the instruct or chat version is the one you want.

## Conclusion

A large language model is not a mind on the other side of the screen. It is a function, stored as a file of billions of numbers, that reads tokens and predicts the next one. Everything else, the answers, the memory, the personality, comes from running that function in a loop, from the application that resends the conversation, and from extra training that taught it to behave like an assistant.

In this article we covered:

- the shift from one model per problem to foundation models, adapted to a domain with prompts, RAG, or fine-tuning;
- the model as a function that predicts the next token, and how a loop around it writes whole answers;
- why a chatbot seems to remember, and what the context window means in practice;
- how tokens and embeddings turn text into numbers that carry meaning;
- what "7 billion parameters" means, how large the files are, and how quantization makes them fit on a laptop;
- the encoder and the decoder, and why chat models are decoder-only;
- the difference between base models and instruct or chat models.

The [next article]({{ site.baseurl }}/choosing-and-using-an-ai-model/) closes this introduction with the practical questions: which model to choose for which task, why an AI application is mostly ordinary software, and what can go wrong.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
