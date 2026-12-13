---
layout: post
title: "Don't Fear Intelligent Machines, Work with Them"
seo_title: "Don't Fear Intelligent Machines: How a Language Model Picks the Next Word"
post_series_id: generative-and-agentic-ai
date: 2026-12-13
author: sasadangelo
slug: dont-fear-intelligent-machines-work-with-them
image: /assets/img/what-you-call-ai-isnt-that-intelligent-hero.svg
excerpt: "Follow one prompt through a real language model, step by step: tokens, vocabulary, embedding matrix, decoder, logits, softmax, and sampling."
categories:
  - "Artificial Intelligence"
---

![Don't Fear Intelligent Machines, Work with Them]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

When people talk about Artificial Intelligence, they often imagine machines that can think, reason, or truly understand. In reality, ChatGPT, Perplexity, and similar tools aren't intelligent at all — they predict the next word in a sequence. That's all Generative AI really does.

The [previous articles]({{ site.baseurl }}/what-ai-really-is/) of this series gave you the intuition; this one opens the box. I follow a single prompt through a real model, step by step, with the real token numbers and the real sizes of the matrices. By the end, I hope you'll see that today's AI isn't here to steal your job or dominate humanity, and that you can start working with it to augment your skills and creativity.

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

On Hugging Face models like Llama 3.1 Instruct, the [`tokenizer.json`](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/blob/main/tokenizer.json) file shows exactly how words are linked to numbers (the vocabulary). The vocabulary is built once, before the model is trained, and among its 128,000 regular entries you find:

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

To capture this, each token is converted into a vector of dimension N, typically hundreds or thousands of dimensions: 768 in small models, 4,096 in Llama 3.1 8B, more than 10,000 in the largest ones. Hard to imagine thousands of dimensions? Picture a 3D space where every word is a point — that's roughly how embeddings work.

![An animated three-dimensional space rotating around the word Queen, shown as a single point]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-queen-3d.gif){:width="854" height="480" loading="lazy" .responsive_img}
*The word "Queen" in the embedding space (3D for simplicity)*

In reality, this high-dimensional space allows the model to encode semantic meaning. As the neural network processes large amounts of text, words become points in this space, and words with similar meanings cluster together. For instance, historical terms form one cluster, musical terms another, and so on. This is how context and meaning emerge from sequences of numbers. Common words used across every context, such as "the", "a", or "therefore", do not belong to a single cluster: each has one vector, shaped by all the contexts in which it appears.

The larger the model's embedding dimension, the better it can capture subtle nuances of language — but higher dimensions also require significantly more computational power.

![Thousands of words in an embedding space, colored by topic: history, music, science, literature, and more form separate clusters, and the word Queen appears both in the history cluster and in the music cluster]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-word-clusters.webp){:width="450" height="450" loading="lazy" .responsive_img}

*Words in the embedding space: topics form clusters, and Queen sits in two of them*

Turning a token into the vector the model processes takes two sub-steps: a lookup in the embedding matrix, which gives the token's meaning, and the addition of its position.

### From Token Numbers to Vectors: The Embedding Matrix

Once the model has split your text into tokens, the next step is to convert those tokens into vectors using the **embedding matrix**, built during training. This matrix has one column for each token of the vocabulary and one row for each dimension, so its size is N × K, where:

- N is the embedding dimension: 4,096 for Llama 3.1 8B;
- K is the size of the vocabulary (the total number of possible tokens): 128,256 for Llama 3.1.

| | **Token 0 `!`** | **…** | **Token 5679 `Ġdog`** | **…** | **Token 128,255** |
|---|---|---|---|---|---|
| **Dimension 1** | 0.004 | … | 0.012 | … | 0.000 |
| **Dimension 2** | -0.012 | … | -0.080 | … | 0.001 |
| **Dimension 3** | 0.031 | … | 0.033 | … | -0.002 |
| **…** | … | … | … | … | … |
| **Dimension 4,096** | -0.008 | … | 0.051 | … | 0.003 |

*The values are illustrative; the real ones are learned during training.*

That is 4,096 × 128,256 = 525,336,576 numbers, more than half a billion of the model's 8 billion parameters, spent only on turning token numbers into vectors. During training, the model learns a static mapping between each token in the vocabulary and a corresponding vector in this matrix. So, every token always starts with the same base vector: token 5679 always becomes column 5679.

### Adding the Position

However, a word alone is not enough. The model also needs to know where that word appears in the prompt: "the dog bit the man" is not "the man bit the dog". To solve this, an additional positional vector is added to each token's embedding. These are vectors like P₀, P₁, P₂, …, which indicate the position of the token in the prompt.

For our prompt, "Who is bigger, a dog or a cat?", by the time the model reaches the word "dog", it has already processed the previous five tokens: *Who*, *is*, *bigger*, the comma, and *a*. When it encounters "dog", the process unfolds as follows:

1. **Tokenization:** the word "dog" is first converted into a token, ID 5679, using the model's tokenizer.
2. **Embedding lookup:** this token ID is then passed to the Embedding component, which retrieves the corresponding vector from the embedding matrix (a one-to-one mapping between tokens and vectors).
3. **Positional encoding:** to indicate where "dog" appears in the sentence, the model adds the positional vector P₅, since "dog" is the sixth token in the sequence and positions are counted from zero.

The resulting sum — the base embedding plus its positional vector — is what the model actually processes. This enriched vector captures both what the word means and where it occurs in the prompt (its position).

![The prompt goes through the tokenizer, dog becomes token 5679, column 5679 of the embedding matrix becomes a vector, and the positional vector P5 is added to obtain the vector V the model processes]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-token-to-vector.webp){:width="790" height="345" loading="lazy" .responsive_img}
*How tokens are converted into embedding vectors*

In practice, if you feed the model N tokens, the embedding layer will output N vectors, each encoding both the token's meaning and its position in the prompt. Our ten tokens become a table of 10 rows and 4,096 columns.

When the vector representation of a token is added to its positional vector, its semantic meaning doesn't change much — the word still belongs to the same general cluster (semantic context) in the embedding space. However, each vector is slightly shifted in a direction that depends on its position in the sequence.

![The embedding layer receives the tokens Who, is, bigger, a, dog, up to the context size, and outputs one vector per token, each the sum of the token embedding and its positional vector, such as V5 = E(dog) + P4]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-embedding-layer.webp){:width="1020" height="418" loading="lazy" .responsive_img}
*Transformation of tokens into embedding vectors, up to the context size*

This is how the original Transformer and the early GPT models work. Llama and most recent models use a more refined technique called *rotary position embeddings* (RoPE): instead of adding a vector at the start, they rotate the vectors inside every attention calculation, by an angle that depends on the position. The goal is the same: the model must know what each token is and where it is.

## Step 4: The Decoder

Before a model like GPT can generate a single word, it needs a starting point — the prompt. The prompt is the text you type, which is converted into tokens by the Tokenizer and then into vectors by the Embedding component. These vectors feed into the next major component of the architecture: the **Decoder**.

![The vectors V1 to V9, one for each token of the prompt Who is bigger a dog or a cat?, enter the Decoder, which can receive up to the context size; above it, the answer dog is bigger than cat]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-decoder-input.webp){:width="748" height="547" loading="lazy" .responsive_img}
*The Decoder receives the vectors from the Embedding component*

In a Transformer-based model, the architecture includes two main components — an Encoder and a Decoder. However, as [the third article]({{ site.baseurl }}/what-a-large-language-model-is/) explained, generative models like ChatGPT or Llama only use the Decoder. The Decoder produces new tokens one step at a time, taking into account all the tokens it has seen so far.

If a model has a context window of 128,000 tokens, the Decoder can accept up to 128,000 input vectors at once — each representing one token in the current prompt or conversation. Together, these vectors form a high-dimensional snapshot of the entire prompt, capturing both what was said and in what order. In the figure, notice how the same word "a" occupies different positions, depending on where it appears in the prompt.

![The words of the prompt Who is bigger a dog or a cat as points in a three-dimensional space, with the title Prompt is the Map to navigate N dimensional space; the word a appears in different positions]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-prompt-map.webp){:width="722" height="411" loading="lazy" .responsive_img}
*The prompt as a map to navigate the N-dimensional space (3D here for simplicity)*

Inside the Decoder, attention mechanisms analyze how these vectors relate to each other. Each layer refines these relationships, deciding which parts of the prompt matter most for the next token. The Decoder of Llama 3.1 8B is a stack of 32 identical layers, and every layer does two things:

1. **Attention.** Each vector looks at the vectors that come before it and takes in information from the ones that matter, the mechanism you met in [the second article]({{ site.baseurl }}/how-machines-learn/). This is also where "Queen" moves toward the monarch or the band, depending on its neighbors.
2. **Feed-forward.** Each vector, on its own, passes through a small neural network that transforms it further.

The table goes into every layer with 10 rows of 4,096 numbers and comes out with the same shape, each row a little more informed by the others. After the last layer, the model takes only the vector in the last position, the one of `?`, because it is the one that has seen the whole prompt.

Conceptually, you can imagine the Decoder as a person driving a car through an unfamiliar, multidimensional landscape (the N-dimensional space). The prompt acts as a map, showing the starting point and highlighting some key landmarks. Certain points are more important — for example, words like "bigger", "dog", "cat" — and the driver pays attention to them while deciding which direction to take.

The car's sensors and GPS represent the attention mechanisms: they help the driver determine which landmarks are relevant at that moment, without the driver truly understanding the city. Each step the driver takes corresponds to processing a token, guided by the landmarks already encountered and how they relate to each other.

In essence, the driver does not "understand" the meaning of the streets or locations; they follow the map and sensor signals to navigate mathematically through the vector space.

![Illustration of a driver pointing at a navigator screen whose map shows the words bigger, dog, and cat connected by a route]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-driver.webp){:width="1000" height="666" loading="lazy" .responsive_img}
*Navigating the N-dimensional space using the prompt as a map (AI generated)*

## Step 5: The Unembedding Matrix and the Logits

Once the car — in the Decoder — has reached a point in the N-dimensional landscape defined by your prompt, it faces a new challenge: which token should come next? Remember, a model's vocabulary contains a very large number of tokens, 128,256 for Llama 3.1. These tokens are discrete points in the continuous high-dimensional space, and most points the car reaches won't have a token exactly at that location.

![Illustration of a puzzled driver next to a map pin marking the final destination, followed by a row of candidate points labeled Next Token?]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-next-token-choice.webp){:width="1000" height="666" loading="lazy" .responsive_img}
*Choose the next token (AI generated)*

Instead, the car finds itself near a cluster of candidate tokens. The task is to choose the "best" one, the token that makes the most sense given the context.

At this stage, the Decoder outputs a **destination vector**, representing the exact point the car has reached. From there, a candidate-selection procedure begins, handled by the Linear and Softmax components of the Transformer.

![The decoder's destination vector is compared with every token of the vocabulary through the unembedding matrix, producing logits; softmax turns them into probabilities, and a sampling step picks the next token]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-next-token.svg){:width="760" height="380" loading="lazy" .responsive_img}
*From the decoder's destination vector to the next token*

The Linear component includes a matrix called the **Unembedding Matrix**, which compares the car's destination vector with every token vector in the vocabulary. This matrix has dimensions K × N, where:

- K is the vocabulary size (the total number of possible tokens): 128,256;
- N is the embedding dimension: 4,096.

Conceptually, you can think of this comparison as measuring cosine similarity — checking which token points most in the same direction as the car. In practice, however, the model uses a dot product, not a normalized similarity. This means the resulting values, called **logits**, are not limited between –1 and 1; they can take any real value depending on how strongly each token vector aligns with the decoder's output. For Llama 3.1, the result is 128,256 logits, one for every token of the vocabulary.

The Unembedding Matrix plays the opposite role of the Embedding Matrix: one maps tokens into the model's space, the other maps the model's output back to the vocabulary. Many models even tie their weights, making the unembedding the transpose of the embedding matrix — so the same geometric space is used for both encoding and decoding. GPT-2 does this; Llama 3.1 8B keeps two separate matrices, so its unembedding adds another 525 million numbers.

![The Linear component multiplies the unembedding matrix, with one row per vocabulary token and one column per model dimension, by the decoder output vector, producing one logit per token; the highest, token 5679 (dog), is highlighted]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-unembedding.webp){:width="1000" height="558" loading="lazy" .responsive_img}
*The unembedding matrix multiplied by the destination vector gives one logit for every token of the vocabulary*

Finally, the logits are passed to the next step, which turns them into probabilities and chooses the token.

## Step 6: Choosing the Next Token

The logits tell how well each token fits, but they are not yet a choice. Choosing takes two sub-steps: softmax turns the logits into probabilities, and a sampling strategy picks one token from them.

### Softmax and Temperature: Turning Logits into Probabilities

Once the Linear layer has calculated the logits — the "cosine similarity" of the car from all candidate tokens — the model needs to convert these numbers into actual probabilities. This is done using the **softmax** function, which ensures that the sum of all token probabilities equals 1, making them true probabilities.

Don't be scared by the formula — it turns similarities into probabilities, showing which tokens are most likely next. Mathematically, it's written as:

![The softmax formula with temperature: P of i equals e to the power of logit i divided by T, divided by the sum over j from 1 to K of e to the power of logit j divided by T]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-softmax-formula.webp){:width="464" height="238" loading="lazy" .responsive_img}

*The softmax formula with temperature*

Where:

- P(i) is the probability of token i,
- logit(i) is the logit of token i,
- K is the size of the vocabulary,
- T is the temperature.

Here's the intuition:

- **Temperature T close to 0** → the differences are amplified. The car strongly favors the tokens that are most likely according to the model, making the generation more predictable.
- **Temperature T = 1** → the probabilities are the ones the model learned.
- **Temperature T above 1** → all probabilities become more similar. The car sees many candidates as almost equally likely, which adds randomness and creativity.

You can see the effect in an interactive softmax example with four values a, b, c, d. In the charts below, the parameter m multiplies the logits, so it works as the inverse of the temperature (m = 1/T): a small m flattens the probabilities, a large m makes the differences between likely and unlikely tokens grow.

![Softmax of four values with a small multiplier m, that is a high temperature: the four bars on the right have almost the same height]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-softmax-high-temperature.webp){:width="400" height="309" loading="lazy" .responsive_img}

*Softmax with high temperature (small m): the probabilities are almost equal*

![Softmax of the same four values with a larger multiplier m, that is a low temperature: one bar is clearly taller than the others]({{ site.baseurl }}/assets/img/what-you-call-ai-isnt-that-intelligent-softmax-low-temperature.webp){:width="400" height="270" loading="lazy" .responsive_img}

*Softmax with low temperature (large m): the most likely token stands out*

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

## Conclusion: Don't Fear Intelligent Machines, Work with Them

By now, it should be clear that the inner workings of a Large Language Model are nothing more than linear algebra in motion. What we call "intelligence" in these systems is, in fact, a vast sequence of mathematical transformations — matrix multiplications, projections, and probability distributions.

If you've made it this far, you probably also realize that LLMs don't reason, don't think, and aren't sentient. They don't "understand" the world; they model the statistical structure of language. So, the idea that they could, on their own, dominate humanity, steal all our jobs, or decide to wipe us out belongs more to science fiction than to science.

Like any technology before it, Generative AI is a tool — powerful, yes, but still a tool — meant to serve human purpose. It helps us bridge the gap between what humans can conceive cognitively and what machines can execute computationally.

Undoubtedly, some tasks will be automated, and jobs will disappear. But, as history teaches, automation also creates new kinds of work. The balance between these two forces will shape the future — and no one can predict exactly where it will lead.

Still, we can look at places where AI-like systems have been part of human activity for years — professional chess is one of them. As I described in [What Chess Teaches Us]({{ site.baseurl }}/what-ai-really-is/), chess engines didn't destroy the game or make grandmasters obsolete: grandmasters embraced the technology to become better players.

As Garry Kasparov beautifully puts it in his [TED Talk](https://www.ted.com/talks/garry_kasparov_don_t_fear_intelligent_machines_work_with_them):

> "Don't fear intelligent machines — work with them."

The next article is an introduction to chatbots: the first step from how a model works to how an application is built around it.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
