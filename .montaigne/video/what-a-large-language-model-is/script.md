---
video: what-a-large-language-model-is
posts: [what-a-large-language-model-is]
language: en
status: approved
---

# What a Large Language Model Is: Foundation Models in Plain English

## Long

### 1. A mind, or a file of numbers?
> A chat window with a blinking cursor; behind it, the outline of a head, thinking. The head dissolves into a grid of numbers labelled "a file", beside a small gear labelled "a program that multiplies them". Then the line through house prices from the last episode, its "next word" arrow growing into a huge block: "an enormous scale".
When you chat with ChatGPT, it feels like someone is on the other side.
Someone who listens, remembers, and thinks.
What's really there is a file full of numbers,
and a program that multiplies them.
In the last episode, we saw how a network learns to predict the next word.
Now let's see what happens when you take that idea to an enormous scale.

### 2. One model per problem
> Three rows, each a full pipeline (data, labels, training, deployment): angry emails, translation, dates in contracts. Then "2021: foundation models", Stanford: one big block trained once, with three thin arrows to the three tasks. A doctor: medical school first, then a specialty. Three labels: prompt, RAG, fine-tuning, "the delta of your domain".
Until a few years ago, every language problem needed its own model.
One to spot angry customer emails. Another to translate them.
A third to pull dates out of contracts.
Each was a separate project, with its own data, its own training, its own team.
Large language models changed this.
In 2021, researchers at Stanford gave the new approach a name: foundation models.
A foundation model is trained once, at enormous cost, on a huge amount of general text.
Then it's adapted to many tasks, at a fraction of that cost.
It's like medical school. Every doctor gets the same foundation, then specializes.
Today, an AI application starts from a model that already knows language.
You add only what's specific to your domain:
a good prompt, your own documents, or a little extra training.

### 3. A model is a function
> "The aliens come from another" goes into a box labelled "the model"; out comes a list of bars: planet 97%, galaxy 2%, then a long tail. "planet" is appended to the text and the text goes back in: a loop. Words appear one by one, until an "end" marker.
Strip away the chat window, and a language model does one thing.
It reads a piece of text, and for every word it knows,
it computes how likely that word is to come next.
Give it: The aliens come from another…
It might say: planet, ninety-seven percent. Galaxy, two percent. And so on.
That's all. Numbers in, numbers out. It's a function.
So where do whole answers come from? From a loop.
The program picks a likely word, adds it to the text,
and calls the function again. And again.
One word at a time, until the model produces a special end marker.
That's why a chatbot's answer appears on your screen word by word.

### 4. Temperature
> A dial labelled "temperature". Low: the top bar is always chosen, the same sentence twice. High: a lower bar is sometimes picked, the sentences vary, and one goes wrong (a red mark).
The program doesn't always pick the most likely word.
A setting called temperature decides how adventurous it is.
At low temperature, it almost always takes the top choice. Answers are predictable.
At higher temperature, it sometimes takes less likely words.
Answers get more varied and creative, and more likely to go wrong.

### 5. Why a chatbot seems to remember
> A chat: "Hi, my name is Anna." … "What is my name?". At each turn, an arrow sends the whole conversation (a stack growing: 1, 3, 5 messages) to a model with no memory (an empty box). A bar labelled "context window" fills up; the oldest messages fade out. A clock and a coin grow with the stack.
If the model is a function, it has no memory.
Call it twice with the same text, and it starts from scratch both times.
So how does a chatbot remember your name, three messages later?
It doesn't. The application around it does.
Every time you send a message, the application sends the whole conversation so far.
"Hi, my name is Anna." "Who wrote Robinson Crusoe?" "What is my name?"
The model reads it all as one text, and continues: "Your name is Anna."
It looks like memory. It's just a longer input.
But a model can read only so much text at a time: its context window.
When the conversation grows too long, the oldest messages are dropped, and forgotten.
And since every message resends the whole history,
long conversations get slower, and more expensive.

### 6. Tokens and embeddings
> "tokenization" cut into "token" + "ization"; "1 token ≈ ¾ of a word"; "limits and prices: in tokens". Each token turns into a column of numbers: a vector. The vector becomes a point in a space; many points, one per token, fill it: "the embedding". King and queen sit close together, bicycle far away. "bank" in "river bank" and in "bank account" gets two different columns.
Last time, we gave every word a number. Real models do it in two steps.
First, a tokenizer cuts the text into pieces called tokens.
Often a token is a whole word. Longer or rarer words are split.
Tokenization becomes token, and ization.
In English, a token is about three quarters of a word.
Every limit and every price of a model is measured in tokens.
Then, each token becomes a vector: a long list of numbers.
A vector is a point, in a space with thousands of dimensions.
The set of these points, one for every token, is called the embedding.
The points are learned during training, and they end up capturing meaning.
King and queen sit close together. Bicycle is far away.
Then attention lets each token look at the others, and adjust its numbers.
That's how bank means one thing in river bank,
and another in bank account.

### 7. What "7 billion parameters" means
> Model names: Llama 7B, Mistral 7B, Llama 70B, the "B" lit up: billions. Our line's 2 numbers beside 7,000,000,000. Two parts: the parameters, and a program that runs them. A Hugging Face folder: model-00001-of-00004.safetensors and its siblings (the weights), tokenizer.json, config.json; then a single model.gguf for llama.cpp and Ollama. The sizes of a 7B model: 16-bit 14 GB, 8-bit 7 GB, 4-bit 3.5–4 GB, 2-bit 2 GB, the bar shrinking; a photo going from sharp to compressed. A laptop. "February 2023: Llama", "llama.cpp", "Ollama", "Hugging Face".
Model names often end with a number. Llama 7B. Mistral 7B. Llama 70B.
The B stands for billions, and it counts the parameters.
They're weights and biases, the same kind of numbers as our line's two.
A 7B model has seven billion of them, all set during training.
Andrej Karpathy sums up an open model in two parts.
The parameters, and a program that runs them.
On Hugging Face, a model is a folder: large files with the weights,
and small ones, with the tokenizer's vocabulary and the configuration.
For llama.cpp and Ollama, it's often packed into a single GGUF file.
Either way, you download files, and the files are the model.
How big is it? It depends on how many bits each number uses.
At sixteen bits, a 7B model takes about fourteen gigabytes.
At four bits, about four.
Using fewer bits is called quantization.
It's like saving a photo as a JPEG: much smaller, still recognizable.
A 4-bit model is a little less accurate, and it fits on an ordinary laptop.
That's what made local AI possible.
In 2023, Meta's Llama weights spread across the internet.
Weeks later, llama.cpp ran them on a laptop. Then Ollama made it one command.
And Hugging Face became the GitHub of models.

### 8. Encoder and decoder
> "2017: the Transformer, built for translation". "Hello World" enters the encoder, which reads it all and turns it into a block of meaning; the decoder writes "Ciao", then "Mondo", then the end marker, looking back at the meaning and at what it wrote. Then three columns: encoder only (BERT: understanding, search), encoder and decoder (translation), decoder only (GPT, Llama, ChatGPT), the last one lit.
The original Transformer, in 2017, was built for translation. It had two halves.
Say we translate Hello World into Italian.
The encoder reads the whole English sentence,
and turns it into numbers that represent its meaning.
The decoder writes the Italian, one token at a time.
It looks at that meaning, and at what it has already written.
Ciao. Then Mondo. Then the end marker.
Researchers soon found that each half works on its own.
Encoder-only models, like Google's BERT, are good at understanding and searching text.
Decoder-only models continue a text. That's GPT, Llama, and the models behind ChatGPT.
Your question is just the beginning of a text, and the model continues it.
Exactly the task we saw with Robinson Crusoe.

### 9. Base models and chat models
> "What is the capital of France?" goes into a base model; out come more questions: "What is the capital of Germany?", "What is the capital of Spain?". Then two steps: 1, questions paired with good answers; 2, two answers side by side and a thumb up on the better one. Out comes an assistant. Two file names: Llama-3-8B (base) and Llama-3-8B-Instruct (chat), the second lit; "Instruct or Chat", as in Llama-2-7b-chat.
One last piece: why ChatGPT answers your question, instead of rambling.
A model trained only to predict the next word is called a base model.
Ask it: What is the capital of France?
It might go on: What is the capital of Germany? What is the capital of Spain?
On the internet, questions often come in lists. It's not wrong. It continues the text.
To get an assistant, the base model is trained further, in two phases.
First, on many examples of questions paired with good answers.
Then people compare answers and mark the better one, and the model learns to prefer it.
That's where it learns to be polite, to refuse harmful requests, and to say "I'm not sure".
The result is an instruct, or chat, model.
When you download one, look for Instruct, or Chat, in its name. That's the one you want.

### 10. Recap and next episode
> The chat window again; the head is replaced by four labels: a file of numbers, a loop, the resent conversation, extra training. The end card: code4projects.org, What a Large Language Model Is; next episode: Choosing and Using an AI Model.
So, a large language model is not a mind on the other side of the screen.
It's a function, stored as a file of billions of numbers, that predicts the next token.
The answers come from a loop. The memory, from the application.
The manners, from extra training.
In the next episode: which model to choose for which task, and what can go wrong.
The full article is linked below. See you there.

## Short

### 1. What ChatGPT really is
> "ChatGPT is…": "a mind" appears and is struck through; then, large, "a function". f(x): text goes in a box, the next token comes out.
What is ChatGPT, really? Not a mind. A function.
Like the ones from school: something goes in, something comes out.
Here, text goes in, and out comes the next token.

### 2. Tokens
> "tokenization" cut into "token" + "ization"; each token turns into a column of numbers.
A token is a piece of text. Often a whole word.
Longer words are split: tokenization becomes token, and ization.
Each token becomes a long list of numbers, so the function can compute with it.

### 3. It predicts the next token
> "The aliens come from another" → the box → bars: planet 97%, galaxy 2%, world, dimension.
Give it: The aliens come from another…
It gives a probability to every token it knows.
Planet, ninety-seven percent. Galaxy, two percent.

### 4. A loop writes the answer
> "planet" is appended and the text goes back in: a loop, token after token, the answer grows. A dial "temperature": sometimes a lower bar is picked.
A program picks one token, adds it to the text,
and calls the function again, with the longer text.
Token after token, that loop writes the whole answer.
It doesn't always pick the top one: a setting called temperature
lets it sometimes take a less likely word, so answers vary.

### 5. Its memory is an illusion
> A box labelled "no memory"; a chat: "Hi, my name is Anna." … "What is my name?"; a stack growing at each turn, 1, 3, 5 messages, all sent into the box; "Your name is Anna."; "an illusion".
A function has no memory. Call it twice, and it starts from scratch.
So how does a chatbot remember your name?
It doesn't. Every time, the app resends the whole conversation.
The model reads it all as one text, and continues it.
It looks like memory. It's just a longer input.

### 6. A file of numbers
> A file full of numbers, "7B = 7,000,000,000 parameters", "≈ 4 GB at 4 bits"; beside it a gear, "a program", an arrow to "the next token".
And the model itself? It's a file.
Inside, billions of numbers set during training: the parameters.
A 7B model has seven billion of them, about four gigabytes at four bits.
Next to it, a program that uses them to compute the next token.

### 7. Inside: only the decoder
> "Encoder: reads" and "Decoder: writes", side by side: "Hello World" → "Ciao Mondo". The encoder fades, the decoder stays lit: "chat models". A question, and the decoder continues it.
The first Transformer had two halves.
An encoder, that reads a text, and a decoder, that writes one, token by token.
A translator uses both: it reads English, and writes Italian.
Chat models keep only the decoder.
Your question is the start of a text, and the model continues it.

### 8. A function, a file, a loop
> Three icons in a row: f(x), a file, a loop arrow. "Full video on the channel".
So: a function that predicts the next token,
a file of numbers, and a program that runs it in a loop.
The full video explains every piece.

## Pronunciation
- 2021: twenty twenty-one
- 2023: twenty twenty-three
- 2017: twenty seventeen
- 7B: seven B
- 70B: seventy B
- 4-bit: four-bit
- llama.cpp: llama C P P
- Llama: lah-ma
- Ollama: oh-lah-ma
- Karpathy: kar-pah-thee
- BERT: burt
- GPT: G P T
- Ciao: chow
- GGUF: G G U F
- ization: eye-zay-shun

## Notes

The third episode of the series on YouTube, after How Machines Learn, whose end announces it ("we'll
open a real language model"). Part 3 of the series (How a Neural Network Learns, backpropagation)
stays out of the episodes, as a deep dive linked from the descriptions.

Facts, all from the post: one model per problem (angry emails, translation, dates in contracts);
foundation models named by Stanford researchers in 2021; trained once at enormous cost, adapted at a
fraction of it; the medical-school comparison; prompt, RAG and fine-tuning as the delta of a domain;
"The aliens come from another" → planet 97%, galaxy 2%; the loop and the end marker; temperature;
Anna and Robinson Crusoe; the context window, cost and speed; tokenization → token + ization; a
token is about ¾ of an English word; limits and prices in tokens; embeddings, king and queen near,
bicycle far; bank in river bank and bank account; Llama 7B, Mistral 7B, Llama 70B; Karpathy's two
files; a 7B model at 16, 8, 4 and 2 bits: about 14, 7, 3.5–4 and 2 GB; quantization as a JPEG;
February 2023, Meta's Llama, llama.cpp (Georgi Gerganov), Ollama, Hugging Face as the GitHub of
models; the 2017 Transformer for translation, Hello World → Ciao Mondo; BERT (Google, 2018) as
encoder-only, GPT and Llama as decoder-only; base models continuing "What is the capital of
France?" with more questions; instruction tuning and learning from human feedback; Llama-3-8B and
Llama-3-8B-Instruct.

What the script says differently from the post:

- The model's files, as the author corrected them (2026-12-28): Karpathy's "two files" (the
  parameters and run.c, for Llama 2 70B) is now "two parts"; on Hugging Face a model is a folder
  (the weights in .safetensors files, often split, tokenizer.json and tokenizer_config.json,
  config.json); llama.cpp and Ollama often use a single GGUF file. The post is to be corrected the
  same way.
- Instruct or Chat: the names depend on the maker (Llama-2-7b-chat, Meta-Llama-3-8B-Instruct,
  Mistral and Qwen "Instruct", Gemma "-it"); both are tuned from a base model, so the script says
  "look for Instruct, or Chat". The post says "instruct or chat model" and names only Instruct.

- Embeddings: the post says the embedding turns each token into a vector; the script, as the author
  asked, calls each token's list of numbers a vector, a point in a space with thousands of
  dimensions, and the embedding the set of these points, one for every token.

- "At four bits, about four" (gigabytes): the post says 3.5–4 GB; the screen shows 3.5–4 GB.
- "Hugging Face became the GitHub of models": the post says it is where thousands of models are
  shared, "much as GitHub is for code".
- The two training phases are described, not named (instruction tuning, human feedback); the screen
  shows their names.
- "In 2023, Meta's Llama weights spread": the post says February 2023, when Meta released the models
  to researchers; the screen shows February 2023.

Cut from the post: the reader list of the introduction; the LangChain series (it is code: the
description links it); the OpenAI tokenizer page; the vocabulary size (tens of thousands to over a
hundred thousand tokens); the 8-bit and 2-bit sizes in the voice (on screen only); Georgi
Gerganov's name in the voice (on screen); T5; the full table of the three architectures (two of its
columns are said, the third is on screen); the Llama-3-8B names in the voice (on screen).

Illustrative, not data: the head behind the chat window; the pipelines' boxes; the tail of the
probability bars after planet and galaxy; the temperature sentences; the clock and the coin of the
cost; the map of embeddings and the numbers in the vectors; the photo compressed; the thumb up of
human feedback.

The Short, rewritten at the author's request (2026-12-28): the first version was built on "ChatGPT
doesn't remember you"; the author wants the emphasis on what an LLM is, a function that predicts the
next token, with memory as an illusion that follows from it, the model as a file of numbers and a
program, and the encoder and decoder if time allows. Up to 140 seconds (X's limit for a video), so
it has 8 scenes. Its facts are the post's: token + ization, planet 97% and galaxy 2%, temperature,
Anna, 7B and about 4 GB at 4 bits, Hello World → Ciao Mondo, decoder-only chat models. Illustrative:
the f box, "something in, something out", the numbers under the tokens, "What is a token?" and its
answer, "far beyond our galaxy" after planet.

Next episode: Choosing and Using an AI Model (`choosing-and-using-an-ai-model`). Previous: How
Machines Learn.
