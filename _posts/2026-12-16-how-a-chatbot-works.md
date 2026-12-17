---
layout: post
title: "Build Your Own Chatbot with Python and LangChain: Introduction"
seo_title: "How a Chatbot Works: Memory, Context Window, RAG, and Agents"
post_series_id:
  - llm-chatbot-langchain
  - generative-and-agentic-ai
date: 2026-12-16
author: sasadangelo
medium: true
slug: how-a-chatbot-works
image: /assets/img/how-a-chatbot-works-hero.svg
excerpt: "A chatbot is a loop around a model that remembers nothing. The ideas behind every chatbot, from roles and memory to RAG and agents."
categories:
  - "Artificial Intelligence"
---

![Build Your Own Chatbot with Python and LangChain: Introduction]({{ site.baseurl }}/assets/img/how-a-chatbot-works-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

The previous articles of this series opened the model. [Don't Fear Intelligent Machines, Work with Them]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/) followed one prompt through Llama, and [Inside the Decoder]({{ site.baseurl }}/how-attention-works/) showed how the words of that prompt look at each other. Text goes in, one token comes out, and a loop repeats it until the answer is complete.

But nobody chats with a function. When you type in ChatGPT, an application stands between you and the model, and it does far more than it seems: it remembers for the model, decides what the model sees, and chooses which model to call. As [Choosing and Using an AI Model]({{ site.baseurl }}/choosing-and-using-an-ai-model/) put it, an AI application is mostly ordinary code, and a chatbot is the best example.

This article is the map of that application, with no code to install. It opens the series in which I build a chatbot in Python with LangChain: the concepts come here, the code comes in the next four parts.

You should read this article if:

- you want to know what happens when you press Enter in ChatGPT;
- you are about to build a chatbot and want the concepts before the code;
- you hear "context window", "RAG", or "agent" and want to know where each one fits.

## How This Series Is Structured

This article is the introduction to *Build Your Own Chatbot with Python and LangChain*. Most concepts below are built in one of the four tutorials:

| **Concept** | **Where it is built** |
|---|---|
| Chat loop, providers, protocols, and models | [Architecture and Core Setup]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-1/) |
| Chat history, system prompt, memory strategies, generation parameters | [Memory, Parameters, and Logging]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-2/) |
| RAG with a vector store | [Retrieval-Augmented Generation (RAG)]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-3/) |
| Web interface with Streamlit | [Web UI with Streamlit]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-4/) |

A few concepts, such as saved sessions, multiple users, an API for many clients, document spaces, and agents, go beyond these four parts. I describe them here so that you know where a chatbot goes next.

## The Chat Loop

Think of a ticket counter: you ask, the clerk answers, you ask again, until you leave. A chatbot is the same loop, written in code:

```python
while True:
    question = input("You: ")
    if question == "/bye":
        break
    answer = model.invoke(question)
    print("Assistant:", answer)
```

Three steps repeat: read the user's input, ask the model for an answer, show it. The loop ends when the user closes the conversation. Every chatbot you have used, from ChatGPT to the assistant on your bank's website, has this loop at its core.

![The chat loop: the user writes a question, the application sends it to the model, the model writes the answer one token at a time in an inner loop, the application shows the answer, and the outer loop starts again until the conversation ends]({{ site.baseurl }}/assets/img/how-a-chatbot-works-loop.svg){:width="760" height="400" loading="lazy" .responsive_img}
*Two loops: one turn per question outside, one token at a time inside*

There are actually two loops. [What a Large Language Model Is]({{ site.baseurl }}/what-a-large-language-model-is/) showed the inner one: the model writes an answer one token at a time, until it produces an end marker. The chat loop is the outer one, with one turn for each question. The rest of this article is about what goes into `model.invoke` and what happens around it.

## Messages and Roles

A conversation is not one long string but a list of messages. Each message has its text and a *role*, which says who wrote it:

| **Role** | **Who writes it** | **Example** |
|---|---|---|
| **system** | the developer of the chatbot, before the conversation starts | "You are the assistant of Code4Projects." |
| **user** | the person typing | "Who is Robinson Crusoe?" |
| **assistant** | the model | "Robinson Crusoe is the main character of a novel by Daniel Defoe." |
| **tool** | a program the model asked to use | the result of a web search |

The format comes from OpenAI's [Chat Completions API](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create/), which almost every provider now accepts. A short conversation looks like this:

```json
[
  {"role": "system", "content": "You are the assistant of Code4Projects."},
  {"role": "user", "content": "Who is Robinson Crusoe?"},
  {"role": "assistant", "content": "Robinson Crusoe is the main character of a novel by Daniel Defoe, published in 1719."}
]
```

The model still reads one sequence of tokens, as in [Don't Fear Intelligent Machines]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/). Before the call, the list becomes that sequence, with special tokens that mark where each message starts and who wrote it. The model learned these markers during training, and that is how it knows when it is its turn to speak. Recent OpenAI models call the system role *developer*, but the idea is the same. The tool role comes back at the end of this article.

## The Model Remembers Nothing

Here is a typical conversation with the loop above, which sends the model only the last question:

> **You:** Who is Robinson Crusoe?
>
> **Assistant:** Robinson Crusoe is the main character of a novel by Daniel Defoe, a sailor who survives for 28 years on a desert island.
>
> **You:** How did he get to the desert island?
>
> **Assistant:** Could you tell me who you are referring to? I need more context to answer.

The second answer is not a bug. The model received only "How did he get to the desert island?", and nothing in that sentence says who "he" is. As [What a Large Language Model Is]({{ site.baseurl }}/what-a-large-language-model-is/) explained, a model is a function: it keeps nothing from one call to the next.

The fix is in the application. At every turn, it sends the whole conversation so far, not only the new question. The model reads the first question, its own answer, and the new question, and "he" becomes Robinson Crusoe, who reached the island after a shipwreck.

![The same second question sent twice: without history the model receives only how did he get to the desert island and asks who he is; with history it receives the first question, the first answer, and the new question, and answers that a shipwreck brought Robinson Crusoe to the island]({{ site.baseurl }}/assets/img/how-a-chatbot-works-history.svg){:width="760" height="420" loading="lazy" .responsive_img}
*The model does not remember: the application resends the conversation*

> The memory you feel when you chat is a longer input.

## The Context Window

Think of a desk: the model can only work on the papers that fit on it. The *context window* is the size of that desk, the maximum number of tokens a model handles in one call. It counts input and output together: the system prompt, the history, the new question, and the answer the model writes.

The limit comes from the model itself. In [Don't Fear Intelligent Machines]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/), every token entered the decoder as a vector, and the decoder accepts a fixed maximum number of them: 131,072 for Llama 3.1. Anything beyond that does not fit. Size also has a price: as [Inside the Decoder]({{ site.baseurl }}/how-attention-works/) showed, attention compares every token with every token before it, so a long conversation is slower and, with paid services, more expensive.

The window you use can be smaller than the one the model allows. A local runtime like Ollama lets you choose it, to save memory on your laptop, and you will meet that setting again among the generation parameters.

## Managing the Context Window

A long meeting does not keep every word: someone writes the minutes. A chatbot faces the same choice. Resending everything makes the conversation grow at every turn, until it no longer fits in the window. Some chatbots warn you that the oldest part of the conversation will be compacted; others start forgetting the beginning without saying anything. Behind either behavior there is a strategy, and three are common:

- **Keep everything.** The history goes in full until it reaches the limit. Simple, and fine for short conversations.
- **Sliding window.** Only the last N messages are sent. The model forgets the beginning of the conversation, but the size of each call stays the same.
- **Summary.** The last X messages are sent as they are, and the older ones are replaced by a summary that the model itself writes. The details fade, the main points remain.

![Three strips of the same long conversation: keep everything sends all messages until the limit; the sliding window sends only the last N messages; the summary sends a short summary of the older messages followed by the last X messages]({{ site.baseurl }}/assets/img/how-a-chatbot-works-memory.svg){:width="760" height="400" loading="lazy" .responsive_img}
*Three ways to make a long conversation fit*

Real chatbots often combine them, for example keeping everything until the window is almost full and then switching to a summary. Whatever the strategy, one message is never dropped: the system prompt.

## The System Prompt

Before a new employee meets the first customer, someone tells them who they work for and what they may promise. The system prompt is that briefing. Before the conversation starts, the chatbot puts a message with the system role at the top of the list:

```text
You are Chatty, the assistant of Code4Projects.
Answer in a friendly, concise way.
If you do not know something, say so instead of guessing.
Today's date is 16 December 2026.
```

The user does not see it, but it travels with every call. It gives the chatbot its identity, its tone, and its rules, and it supplies facts the model cannot know, such as today's date. Two chatbots built on the same model can behave very differently, and much of the difference comes from here.

## Providers, Protocols, and Models

Three words get mixed up more than any others when people start working with AI systems. Think of a phone call: the phone company connects you, you both speak the same language, and a person answers. In a chatbot, these are the provider, the protocol, and the model.

- **Provider.** The company or service that runs the models and gives you access to them. OpenAI, Anthropic, Google, and IBM with [watsonx.ai](https://www.ibm.com/products/watsonx-ai) run models in their data centers. [Ollama](https://ollama.com/) is an open-source program that runs models on your own computer, so your laptop becomes the provider. Two common mix-ups: ChatGPT is OpenAI's app, not a provider, and Meta builds the Llama models, while Ollama is an independent project that runs them.
- **Protocol.** How a client talks to the provider: the address, the format of the request, and the format of the answer. OpenAI's Chat Completions API became the de facto standard, so "the OpenAI protocol" means this format, not the company. Other providers have their own protocol. Ollama has its native API and, since 2024, also an [OpenAI-compatible endpoint](https://ollama.com/blog/openai-compatibility): the same provider speaks two protocols.
- **Model.** The weights that write the answer: GPT, Claude, Gemini, Granite, Llama 3.1, Qwen2.5, Gemma 4. As [Choosing and Using an AI Model]({{ site.baseurl }}/choosing-and-using-an-ai-model/) explained, each one has its own size, quantization, context window, and cost.

| **Concept** | **Question it answers** | **Examples** |
|---|---|---|
| **Provider** | Who runs the model? | OpenAI, Anthropic, Google, IBM watsonx.ai, Ollama |
| **Protocol** | How do I talk to it? | OpenAI Chat Completions, Ollama API, Anthropic Messages |
| **Model** | Which weights write the answer? | GPT, Claude, Gemini, Granite, Llama 3.1, Gemma 4 |

A good chatbot keeps the three separate and configurable, so that moving from a cloud model to a local one is a change in a file, not in the code:

```yaml
provider: ollama
protocol:
  name: openai
  api_url: http://localhost:11434/v1
model:
  name: llama3.1:8b
```

The part of the chatbot that reads this configuration and calls the right provider with the right protocol is often called a *model gateway*. The rest of the chatbot only knows one thing: send these messages, get an answer.

![The chatbot sends its messages to a model gateway, which reads the configuration and reaches each provider with its protocol: OpenAI and watsonx.ai in the cloud, Ollama on the laptop through either the Ollama API or the OpenAI-compatible endpoint, and each provider serves its models]({{ site.baseurl }}/assets/img/how-a-chatbot-works-gateway.svg){:width="760" height="420" loading="lazy" .responsive_img}
*One gateway, many providers, protocols, and models*

## Generation Parameters

The gateway also passes the settings that shape each answer. [Part 2]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-2/) of the tutorials uses these:

```yaml
parameters:
  temperature: 0.9
  max_tokens: 500
  top_k: 40
  top_p: 0.9
  repeat_penalty: 1.1
  context_size: 8192
```

- `temperature`: how bold the choice of each token is. Low values give predictable answers, high values give varied ones.
- `max_tokens`: the maximum length of the answer, in tokens.
- `top_k`: the model picks only among the k most likely tokens.
- `top_p`: the model picks among the most likely tokens until their probabilities add up to p.
- `repeat_penalty`: lowers the probability of tokens the model has already used, so that it does not repeat itself. A value of 1.0 turns it off.
- `context_size`: the context window to use, in tokens, up to the maximum the model allows.

[Don't Fear Intelligent Machines]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/) showed where temperature, top-k, and top-p act inside the model. Not every provider accepts every parameter, and the names change: Ollama, for example, calls the context window [`num_ctx`](https://docs.ollama.com/modelfile). Translating them is another job of the gateway.

## From a Script to a Service

The loop so far serves one person, in one terminal, and forgets everything when it stops. A chatbot that people use every day needs three more things.

### Sessions and Persistence

ChatGPT, Claude, and Gemini list your conversations in a sidebar on the left. Each one is a *session*, with its own ID, its own history, and its own settings. The chatbot saves sessions in a database, so that a restart does not lose them and you can go back to an old conversation and continue it.

### Many Users

As soon as two people use the same chatbot, each one must see only their own sessions. That takes *authentication*, to know who is asking, and *authorization*, to check that a session belongs to the user who asks for it. Knowing a session ID should never be enough to read someone else's conversation.

### One API, Many Clients

A chatbot often has more than one face: a web page, a command line, a plugin in the code editor, a bot in the company chat. If each client contained the chatbot's logic, the same code would exist several times. Instead, the chatbot exposes an API to create and list sessions, send messages, and change the configuration, and every client calls it.

![Three clients, a web page, a command line, and an editor plugin, call the same chatbot API; behind it the chatbot core holds sessions, memory, and the model gateway, saves sessions in a database, checks users, and calls the providers]({{ site.baseurl }}/assets/img/how-a-chatbot-works-service.svg){:width="760" height="420" loading="lazy" .responsive_img}
*Many clients, one API, one place for the logic*

## Teaching the Chatbot Your Business

A model knows what was in its training data, up to a cut-off date. It does not know your products, your manuals, or last week's tickets. There are two ways to give it this knowledge.

**Fine-tuning** continues the training on your data, so the weights change, as in [How a Neural Network Learns]({{ site.baseurl }}/how-a-neural-network-learns/). It takes time, data, and computing power, and every change in your information means training again. It works well to teach a style, a format, or a vocabulary. It works poorly for information that changes every week.

**RAG**, short for *retrieval-augmented generation*, does not touch the model. The name comes from a [2020 paper](https://arxiv.org/abs/2005.11401) by researchers at Facebook AI. Think of an open-book exam: the student does not memorize the book, but looks up the right page when the question arrives. RAG works in two phases:

1. **Indexing**, once and again whenever the documents change. The documents are split into chunks, an *embedding model* turns each chunk into a vector, and the vectors go into a *vector store*, grouped in collections.
2. **Retrieval**, at every question. The question becomes a vector too, the vector store returns the chunks closest to it, and the chatbot adds them to the prompt. The model answers by reading them.

![RAG in two phases: during indexing, documents are split into chunks, turned into vectors by an embedding model, and saved in a collection of the vector store; at query time, the question becomes a vector, the closest chunks come back, and they go into the prompt together with the question before the model answers]({{ site.baseurl }}/assets/img/how-a-chatbot-works-rag.svg){:width="760" height="460" loading="lazy" .responsive_img}
*Index the documents once, retrieve the right pieces at every question*

| **Property** | **Fine-tuning** | **RAG** |
|---|---|---|
| **What changes** | The weights of the model | The prompt of each call |
| **New information** | Train again | Index the new documents |
| **Good for** | Style, format, vocabulary | Facts that change, private documents |
| **Sources** | Hidden in the weights | Can be shown next to the answer |

In a chatbot with many sessions, documents need boundaries too. Each set of documents lives in its own collection, a *space* with its own ID, and each session records the spaces it may use. When a question arrives, the chatbot searches only the spaces of that session. A conversation about one contract never sees the documents uploaded for another, and, together with authorization, a user never sees someone else's files.

## From Chatbot to Agent

So far, the model can only talk. Recent chatbots also let it act. Along with the messages, the chatbot tells the model which tools it can use: search the web, query a database, send an email, run some code. When the model needs one, it does not answer the user. It answers the chatbot with a request, such as "call the search tool with these words". The chatbot runs the tool, adds the result to the conversation as a message with the tool role, and calls the model again. The model can ask for another tool or write the final answer. OpenAI calls this [function calling](https://developers.openai.com/api/docs/guides/function-calling), and every major provider offers it.

The model stays the brain, which decides what to do; the tools become its hands, which act in the real world. A chatbot with hands is an *agent*. Later in this series, [Understanding MCP]({{ site.baseurl }}/understanding-mcp-the-protocol-for-agent-tool-communication/) shows how agents connect to tools, and [Understanding A2A]({{ site.baseurl }}/understanding-a2a-the-protocol-for-agent-collaboration/) how agents work with each other.

## Conclusion

A chatbot looks like a conversation with a mind. Underneath, it is a loop around a model that remembers nothing, and most of what makes a chatbot good lives in the ordinary code around that model: what to send, what to forget, which model to call, and which documents to add.

In this article we covered:

- the chat loop, and the messages with their roles;
- why the model remembers nothing, and how the application resends the conversation;
- the context window, and three strategies to manage it;
- the system prompt, which gives the chatbot its identity;
- providers, protocols, and models, and the generation parameters;
- sessions, multiple users, and one API for many clients;
- fine-tuning and RAG, and why RAG fits business data that changes;
- how tools turn a chatbot into an agent.

The [first tutorial]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-1/) starts building this chatbot in Python with LangChain: the loop, and the providers, protocols, and models behind it.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
