---
layout: post
title: "What You Call AI Isn't That Intelligent: How a Language Model Picks the Next Word"
seo_title: "What You Call AI Isn't That Intelligent"
post_series_id: generative-and-agentic-ai
date: 2026-12-13
author: sasadangelo
slug: what-you-call-ai-isnt-that-intelligent
image: /assets/img/what-you-call-ai-isnt-that-intelligent-hero.svg
excerpt: "Follow one prompt through a real language model, step by step: tokens, vocabulary, embedding matrix, decoder, logits, softmax, and sampling."
categories:
  - "Artificial Intelligence"
---

![What You Call AI Isn't That Intelligent: How a Language Model Picks the Next Word]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

When people talk about Artificial Intelligence, they often imagine machines that can think, reason, or truly understand. In reality, ChatGPT, Perplexity, and similar tools aren't intelligent at all — they predict the next word in a sequence. That's all Generative AI really does.

If that sounds hard to believe, let's break it down to its core, in the simplest terms, to see why this is the case.

The [four-part introduction]({{ site.baseurl }}/what-ai-really-is/) to this series explained where AI comes from and why Generative AI is only the tip of the AI iceberg, [how machines learn]({{ site.baseurl }}/how-machines-learn/), [what a large language model is]({{ site.baseurl }}/what-a-large-language-model-is/), and [how to choose and use one]({{ site.baseurl }}/choosing-and-using-an-ai-model/). Those articles give you the intuition. This one opens the box: I take a single prompt and follow it through a real model, step by step, with the real token numbers and the real sizes of the matrices.

By the end of this article, I hope you'll see that today's AI isn't here to steal your job (not intentionally at least), dominate humanity, or kill us all — and that there's no reason to fear it. Instead, you can start working with AI to augment your skills, creativity, and possibilities.

You should read this article if:

- you have read the introduction and want to see what really happens inside the model, one step at a time;
- you have met settings like temperature, top-k, and top-p and want to know exactly where they act;
- you want a concrete argument for why a chatbot's fluency is not the same as understanding.

## The Example: One Prompt, One Model

To keep everything concrete, I use one prompt for the whole article:

> Who is bigger, a dog or a cat?

and one model: [Llama 3.1 8B Instruct](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct), an open model from Meta. I chose it because everything about it is public: its tokenizer and its configuration file are published on Hugging Face, so every number in this article can be checked. Where it helps, I also show what GPT-4o does with the same prompt, using OpenAI's public tokenizer.

| **Property** | **Value** | **What it means** |
|---|---|---|
| **Vocabulary size** | 128,256 tokens | How many different pieces of text the model knows |
| **Embedding dimension** | 4,096 | How many numbers describe each token |
| **Decoder layers** | 32 | How many times the vectors are refined |
| **Context window** | 131,072 tokens | How much text the model can read at once |
| **Parameters** | about 8 billion | All the numbers learned during training |

![The full journey of one prompt through Llama 3.1 8B: 10 tokens, 10 token IDs, a 10 by 4,096 matrix of embeddings, 32 decoder layers, one destination vector of 4,096 numbers, 128,256 logits, probabilities, and one chosen token]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-full-pass.svg){:width="760" height="420" loading="lazy" .responsive_img}
*The journey we are about to follow, with the real sizes of Llama 3.1 8B*

What looks like a digital brain that understands language is actually a huge neural network trained on massive amounts of data. They may sound like brains that learn, but in reality, they're gigantic matrices predicting one token at a time — pure linear algebra. Let's follow the prompt through them.

## Step 1: Text Becomes Tokens

Neural networks don't see text — they only process numbers, as [the second article]({{ site.baseurl }}/how-machines-learn/) showed. When you type a prompt, it's split into chunks called tokens, each mapped to a number stored in a vocabulary. So the model doesn't truly understand your words; it processes sequences of integers. The LLM component that does this is called the **Tokenizer**.

Here is our prompt, split by the Llama 3.1 tokenizer, with the numbers that GPT-4o uses for the same tokens:

| **Position** | **Token** | **Llama 3.1 ID** | **GPT-4o ID** |
|---|---|---|---|
| 0 | `Who` | 15546 | 20600 |
| 1 | `Ġis` | 374 | 382 |
| 2 | `Ġbigger` | 11493 | 17791 |
| 3 | `,` | 11 | 11 |
| 4 | `Ġa` | 264 | 261 |
| 5 | `Ġdog` | 5679 | 6446 |
| 6 | `Ġor` | 477 | 503 |
| 7 | `Ġa` | 264 | 261 |
| 8 | `Ġcat` | 8415 | 9059 |
| 9 | `?` | 30 | 30 |

A few things to notice:

- **Ten tokens.** Seven words and three punctuation marks. The comma and the question mark are tokens of their own.
- **The space belongs to the word.** The `Ġ` symbol is how the Llama tokenizer writes a space. `Ġdog` means "a space followed by *dog*", and it is a different token from `dog` at the start of a sentence.
- **The same word gets the same number.** Both occurrences of `Ġa` are token 264.
- **Every model has its own numbers.** *Dog* is 5679 for Llama and 6446 for GPT-4o.

Common words are usually one token. Rarer words are split into pieces: *tokenization* becomes `Ġtoken` + `ization`, and *Robinson Crusoe* becomes `ĠRobinson`, `ĠCrus`, `oe`. This method, called *Byte Pair Encoding* (BPE), lets a vocabulary of fixed size represent any text. You can see an example in action with [OpenAI's tokenizer](https://platform.openai.com/tokenizer).

## Step 2: Tokens Become Numbers: The Vocabulary

On Hugging Face models like Llama 3.1 Instruct, the `tokenizer.json` file shows exactly how words are linked to numbers (the vocabulary). The vocabulary is built once, before the model is trained, and among its 128,000 regular entries you find:

```json
{
  "model": {
    "type": "BPE",
    "vocab": {
      "Ġbigger": 11493,
      "Ġdog": 5679,
      "Ġcat": 8415,
      "Queen": 53106,
      "ĠQueen": 16657
    }
  }
}
```

The other 256 numbers, up to 128,256, are reserved for *special tokens* that never appear in normal text, such as `<|begin_of_text|>`, which marks the start of a conversation, and `<|eot_id|>`, which marks the end of a turn. Notice also that `Queen` and `ĠQueen` are two different tokens, depending on whether a space comes before the word. The model does not know that they are "the same word": it learns it from how they are used.

What feels like comprehension is, at its core, mathematics and numbers. At the end of step 2, our prompt is a list of ten integers:

> 15546, 374, 11493, 11, 264, 5679, 477, 264, 8415, 30

These tokens are the input of the next LLM component, the Embedding. The number of tokens the model can receive at every interaction is limited by the context size. Each model has its context limit: Llama 3.1 accepts 131,072 tokens, and GPT-4o has a context of 128,000 tokens (128,000 numbers).

## Step 3: Embedding

A single number representing a word doesn't tell the model much without context. This is where embeddings come in. For example, in Llama 3.1 Instruct the token for "Queen" is 53106 (16657 when it follows a space), and in GPT-4o it is 70405. But what that token represents depends entirely on context: it could mean the monarch in a historical or political setting, or the band in a musical one.

To capture this, each token is converted into a vector of dimension N, typically hundreds or thousands of dimensions: 768 in small models, 4,096 in Llama 3.1 8B, more than 10,000 in the largest ones. Hard to imagine thousands of dimensions? Picture a space where every word is a point — that's roughly how embeddings work.

![A two-dimensional map of an embedding space with a royalty cluster (king, crown, throne, princess) and a music cluster (band, concert, guitar, Freddie), with Queen sitting in both depending on its meaning]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-embedding-space.svg){:width="760" height="400" loading="lazy" .responsive_img}
*Words in the embedding space (two dimensions for simplicity)*

In reality, this high-dimensional space allows the model to encode semantic meaning. As the neural network processes large amounts of text, words become points in this space, and words with similar meanings cluster together. For instance, historical terms form one cluster, musical terms another, and so on. This is how context and meaning emerge from sequences of numbers. Common words used across every context, such as "the", "a", or "therefore", do not belong to a single cluster: each has one vector, shaped by all the contexts in which it appears.

The larger the model's embedding dimension, the better it can capture subtle nuances of language — but higher dimensions also require significantly more computational power.

Turning a token into the vector the model processes takes two sub-steps: a lookup in the embedding matrix, which gives the token's meaning, and the addition of its position.

### From Token Numbers to Vectors: The Embedding Matrix

Once the model has split your text into tokens, the next step is to convert those tokens into vectors using the **embedding matrix**, built during training. This matrix has one row for each token of the vocabulary and one column for each dimension, so its size is K × N, where:

- K is the size of the vocabulary (the total number of possible tokens): 128,256 for Llama 3.1;
- N is the embedding dimension: 4,096 for Llama 3.1 8B.

| **Token ID** | **Token** | **Dimension 1** | **Dimension 2** | **Dimension 3** | **…** | **Dimension 4,096** |
|---|---|---|---|---|---|---|
| 0 | `!` | 0.004 | -0.012 | 0.031 | … | -0.008 |
| … | … | … | … | … | … | … |
| 5679 | `Ġdog` | 0.012 | -0.080 | 0.033 | … | 0.051 |
| … | … | … | … | … | … | … |
| 128,255 | a reserved special token | 0.000 | 0.001 | -0.002 | … | 0.003 |

*The values are illustrative; the real ones are learned during training.*

That is 128,256 × 4,096 = 525,336,576 numbers, more than half a billion of the model's 8 billion parameters, spent only on turning token numbers into vectors. During training, the model learns a static mapping between each token in the vocabulary and a corresponding vector in this matrix. So, every token always starts with the same base vector: token 5679 always becomes row 5679.

### Adding the Position

However, a word alone is not enough. The model also needs to know where that word appears in the prompt: "the dog bit the man" is not "the man bit the dog". To solve this, an additional positional vector is added to each token's embedding. These are vectors like P₀, P₁, P₂, …, which indicate the position of the token in the prompt.

For our prompt, "Who is bigger, a dog or a cat?", by the time the model reaches the word "dog", it has already processed the previous five tokens: *Who*, *is*, *bigger*, the comma, and *a*. When it encounters "dog", the process unfolds as follows:

1. **Tokenization:** the word "dog" is first converted into a token, ID 5679, using the model's tokenizer.
2. **Embedding lookup:** this token ID is then passed to the Embedding component, which retrieves the corresponding vector from the embedding matrix (a one-to-one mapping between tokens and vectors).
3. **Positional encoding:** to indicate where "dog" appears in the sentence, the model adds the positional vector P₅, since "dog" is the sixth token in the sequence and positions are counted from zero.

The resulting sum — the base embedding plus its positional vector — is what the model actually processes. This enriched vector captures both what the word means and where it occurs in the prompt (its position).

![The word dog becomes token 5679, its row in the embedding matrix becomes a vector, and the position P5 is added to produce the vector the model processes]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-token-to-vector.svg){:width="760" height="360" loading="lazy" .responsive_img}
*How a token is converted into the vector the model processes*

In practice, if you feed the model N tokens, the embedding layer will output N vectors, each encoding both the token's meaning and its position in the prompt. Our ten tokens become a table of 10 rows and 4,096 columns.

When the vector representation of a token is added to its positional vector, its semantic meaning doesn't change much — the word still belongs to the same general cluster (semantic context) in the embedding space. However, each vector is slightly shifted in a direction that depends on its position in the sequence.

This is how the original Transformer and the early GPT models work. Llama and most recent models use a more refined technique called *rotary position embeddings* (RoPE): instead of adding a vector at the start, they rotate the vectors inside every attention calculation, by an angle that depends on the position. The goal is the same: the model must know what each token is and where it is.

## Step 4: The Decoder

Before a model like GPT can generate a single word, it needs a starting point — the prompt. The prompt is the text you type, which is converted into tokens by the Tokenizer and then into vectors by the Embedding component. These vectors feed into the next major component of the architecture: the **Decoder**.

In a Transformer-based model, the architecture includes two main components — an Encoder and a Decoder. However, as [the third article]({{ site.baseurl }}/what-a-large-language-model-is/) explained, generative models like ChatGPT or Llama only use the Decoder. The Decoder produces new tokens one step at a time, taking into account all the tokens it has seen so far.

If a model has a context window of 128,000 tokens, the Decoder can accept up to 128,000 input vectors at once — each representing one token in the current prompt or conversation. Together, these vectors form a high-dimensional snapshot of the entire prompt, capturing both what was said and in what order.

Inside the Decoder, attention mechanisms analyze how these vectors relate to each other. Each layer refines these relationships, deciding which parts of the prompt matter most for the next token. The Decoder of Llama 3.1 8B is a stack of 32 identical layers, and every layer does two things:

1. **Attention.** Each vector looks at the vectors that come before it and takes in information from the ones that matter, the mechanism you met in [the second article]({{ site.baseurl }}/how-machines-learn/). This is also where "Queen" moves toward the monarch or the band, depending on its neighbors.
2. **Feed-forward.** Each vector, on its own, passes through a small neural network that transforms it further.

The table goes into every layer with 10 rows of 4,096 numbers and comes out with the same shape, each row a little more informed by the others. After the last layer, the model takes only the vector in the last position, the one of `?`, because it is the one that has seen the whole prompt.

Conceptually, you can imagine the Decoder as a person driving a car through an unfamiliar, multidimensional landscape (the N-dimensional space). The prompt acts as a map, showing the starting point and highlighting some key landmarks. Certain points are more important — for example, words like "bigger", "dog", "cat" — and the driver pays attention to them while deciding which direction to take.

The car's sensors and GPS represent the attention mechanisms: they help the driver determine which landmarks are relevant at that moment, without the driver truly understanding the city. Each step the driver takes corresponds to processing a token, guided by the landmarks already encountered and how they relate to each other.

In essence, the driver does not "understand" the meaning of the streets or locations; they follow the map and sensor signals to navigate mathematically through the vector space.

## Step 5: The Unembedding Matrix and the Logits

Once the car — in the Decoder — has reached a point in the N-dimensional landscape defined by your prompt, it faces a new challenge: which token should come next? Remember, a model's vocabulary contains a very large number of tokens, 128,256 for Llama 3.1. These tokens are discrete points in the continuous high-dimensional space, and most points the car reaches won't have a token exactly at that location.

Instead, the car finds itself near a cluster of candidate tokens. The task is to choose the "best" one, the token that makes the most sense given the context.

At this stage, the Decoder outputs a **destination vector**, representing the exact point the car has reached. From there, a candidate-selection procedure begins, handled by the Linear and Softmax components of the Transformer.

![The decoder's destination vector is compared with every token of the vocabulary through the unembedding matrix, producing logits; softmax turns them into probabilities, and a sampling step picks the next token]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-next-token.svg){:width="760" height="380" loading="lazy" .responsive_img}
*From the decoder's destination vector to the next token*

The Linear component includes a matrix called the **Unembedding Matrix**, which compares the car's destination vector with every token vector in the vocabulary. This matrix has dimensions K × N, where:

- K is the vocabulary size (the total number of possible tokens): 128,256;
- N is the embedding dimension: 4,096.

Conceptually, you can think of this comparison as measuring cosine similarity — checking which token points most in the same direction as the car. In practice, however, the model uses a dot product, not a normalized similarity. This means the resulting values, called **logits**, are not limited between –1 and 1; they can take any real value depending on how strongly each token vector aligns with the decoder's output. For Llama 3.1, the result is 128,256 logits, one for every token of the vocabulary.

The Unembedding Matrix plays the opposite role of the Embedding Matrix: one maps tokens into the model's space, the other maps the model's output back to the vocabulary. Many models even tie their weights, making the unembedding the transpose of the embedding matrix — so the same geometric space is used for both encoding and decoding. GPT-2 does this; Llama 3.1 8B keeps two separate matrices, so its unembedding adds another 525 million numbers.

Finally, the logits are passed to the next step, which turns them into probabilities and chooses the token.

## Step 6: Choosing the Next Token

The logits tell how well each token fits, but they are not yet a choice. Choosing takes two sub-steps: softmax turns the logits into probabilities, and a sampling strategy picks one token from them.

### Softmax and Temperature: Turning Logits into Probabilities

Once the Linear layer has calculated the logits — the "cosine similarity" of the car from all candidate tokens — the model needs to convert these numbers into actual probabilities. This is done using the **softmax** function, which ensures that the sum of all token probabilities equals 1, making them true probabilities.

Don't be scared by the formula — it turns similarities into probabilities, showing which tokens are most likely next. Mathematically, it's written as:

```text
probability(i) = e^(logit(i) / T) / sum over j = 1..K of e^(logit(j) / T)
```

Where:

- logit(i) is the logit of token i,
- K is the size of the vocabulary,
- T is the temperature.

Here's the intuition:

- **Temperature T close to 0** → the differences are amplified. The car strongly favors the tokens that are most likely according to the model, making the generation more predictable.
- **Temperature T = 1** → the probabilities are the ones the model learned.
- **Temperature T above 1** → all probabilities become more similar. The car sees many candidates as almost equally likely, which adds randomness and creativity.

You can see the effect on the same five logits at three temperatures:

![Bar charts of the probabilities of planet, galaxy, world, dimension, and star at temperature 0.3, 1, and 2: at 0.3 planet takes 99 percent, at 1 it takes 71 percent, at 2 only 45 percent]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-temperature.svg){:width="760" height="360" loading="lazy" .responsive_img}
*Softmax with low, normal, and high temperature*

In short, the softmax function turns the car's position in the N-dimensional space into a probability map, and the temperature controls how bold or conservative the car will be in choosing its next move.

### Top_k, Top_p, and Sampling

Once the logits have been converted into probabilities with softmax, the car now has a probability map over all tokens. The next step is to decide which token to pick. This is where top_k and top_p come into play.

- **Top_k** selects the first K tokens with the highest probabilities. A typical value is 40–50, providing a good balance between coherence and creativity: the model mostly picks sensible words but can still explore slightly unexpected ones. Lower top_k (e.g., 5–10) → very conservative, predictable text. Higher top_k (e.g., 100–200) → more variety and creativity, but occasionally odd choices. Think of it like telling the car: "I only care about the top K landmarks nearby; pick your next step from them."
- **Top_p** works differently. Instead of a fixed number, it selects the smallest set of tokens whose cumulative probability exceeds a threshold p (e.g., 0.9). If the model is confident, only a few tokens make up 90% of the probability; if uncertain, more tokens are included. Intuition: top_p adapts to context, giving the car flexibility to explore more options when needed.

Once the candidate set is ready, the model must actually pick a token. Today, almost all LLMs use **sampling** by default, meaning they randomly select a token from the candidate set weighted by probability. This allows creativity and variety, controlled by temperature, top_k, and top_p, and it is why the same question can get two different answers.

**Greedy** decoding, which always picks the highest-probability token, is rarely exposed directly to users; with many APIs, setting the temperature to 0 gives nearly the same behavior. Greedy produces predictable, deterministic text and is mostly used for tasks requiring precision or factual consistency.

Metaphor: Greedy is like a car always taking the clearest route; Sampling lets it explore side streets, occasionally discovering interesting detours.

By combining softmax probabilities, temperature, top_k, top_p, and sampling, the model navigates the N-dimensional token landscape step by step, balancing coherence, diversity, and creativity.

## Step 7: Repeat Until the End

The chosen token, say `A`, is not the answer: it is the first token of the answer. The model appends it to the prompt, which now has 11 tokens, and runs the whole journey again, from the embedding of the new token to the decoder, the logits, softmax, and the choice of the next one. Then again, for every token of the answer, until the model picks the special token `<|eot_id|>`, which means "my turn is over".

An answer of a hundred words takes about 130 passes through the 32 layers, each one producing a single token. Each pass does billions of multiplications, and none of them knows what a dog is.

## Don't Fear Intelligent Machines

By now, it should be clear that the inner workings of a Large Language Model are nothing more than linear algebra in motion. What we call "intelligence" in these systems is, in fact, a vast sequence of mathematical transformations — matrix multiplications, projections, and probability distributions.

If you've made it this far, you probably also realize that LLMs don't reason, don't think, and aren't sentient. They don't "understand" the world; they model the statistical structure of language. So, the idea that they could, on their own, dominate humanity, steal all our jobs, or decide to wipe us out belongs more to science fiction than to science.

Like any technology before it, Generative AI is a tool — powerful, yes, but still a tool — meant to serve human purpose. It helps us bridge the gap between what humans can conceive cognitively and what machines can execute computationally.

Undoubtedly, some tasks will be automated, and jobs will disappear. But, as history teaches, automation also creates new kinds of work. The balance between these two forces will shape the future — and no one can predict exactly where it will lead.

Still, we can look at places where AI-like systems have been part of human activity for years — professional chess is one of them. As I described in [What Chess Teaches Us]({{ site.baseurl }}/what-ai-really-is/), chess engines didn't destroy the game or make grandmasters obsolete: grandmasters embraced the technology to become better players.

As Garry Kasparov beautifully puts it in his [TED Talk](https://www.ted.com/talks/garry_kasparov_don_t_fear_intelligent_machines_work_with_them):

> "Don't fear intelligent machines — work with them."

## Conclusion

A language model writes every word with the same procedure: the tokenizer splits the text into tokens, the vocabulary turns them into numbers, the embedding turns the numbers into vectors with a meaning and a position, the decoder refines them, the unembedding matrix compares the result with every token, and softmax and sampling choose the next one. Then it starts again.

In this article we covered:

- how the tokenizer splits a prompt into tokens, and why `Ġdog` and `dog` are different tokens;
- how the vocabulary in `tokenizer.json` maps every token to a number;
- how the embedding matrix, 128,256 × 4,096 in Llama 3.1 8B, and the positional encoding turn numbers into vectors;
- what the 32 layers of the decoder do, and the driver who navigates the space without understanding it;
- how the unembedding matrix produces the logits;
- how softmax, temperature, top_k, top_p, and sampling choose the next token, and how the loop writes a whole answer;
- why all of this is linear algebra in motion, and why the right answer to AI is to work with it.

This closes the introduction to AI. If you are a developer, the [next article]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-1/) moves from theory to practice: building your own chatbot with Python and LangChain, where you will set the temperature yourself.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
