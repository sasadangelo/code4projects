---
layout: post
title: "Inside the Decoder: How Attention Works"
seo_title: "How Attention Works in LLMs, Explained Without Math"
post_series_id: generative-and-agentic-ai
date: 2026-12-16
author: sasadangelo
slug: how-attention-works
image: /assets/img/how-attention-works-hero.svg
excerpt: "Who is \"it\"? How attention lets the words of a sentence look at each other inside a language model, shown with real data and no formulas."
categories:
  - "Artificial Intelligence"
---

![Inside the Decoder: How Attention Works]({{ site.baseurl }}/assets/img/how-attention-works-hero.svg){:width="760" height="400" .responsive_img}

> **This article is optional.** It opens the black box of the [previous article]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/) and explains how attention works. If you prefer to move on to practice, skip to the next part, [Build Your Own Chatbot with Python and LangChain: Introduction]({{ site.baseurl }}/how-a-chatbot-works/). You will not miss anything you need later.

## Introduction

*Don't Fear Intelligent Machines, Work with Them* followed one prompt through Llama, step by step. One step stayed a black box: the *decoder*, the stack of layers where the words of the prompt meet. It is the heart of the model, and the mechanism that makes it work is called *attention*.

This article opens that box with one sentence and one question. There are no formulas, only real numbers from an open model that I ran on my laptop.

You should read this article if:

- you have read that attention is what made ChatGPT possible and want to know what it does;
- you want to understand what happens inside the decoder, the part of a language model that does most of the work;
- you prefer real data from a real model to a metaphor alone.

## The Problem: Who Is "It"?

[How Machines Learn]({{ site.baseurl }}/how-machines-learn/) used a sentence like this one:

> The dog didn't cross the street because it was too tired.

Who is "it"? The dog, because streets do not get tired. Change the last word to "wide", and "it" becomes the street. One word at the end changes the meaning of a word in the middle.

For a model, this is a real problem. As [Don't Fear Intelligent Machines]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/) showed, every token enters the model as a vector taken from the embedding matrix, together with the information about its position. Neither depends on the other words: in both sentences "it" is the same token in the same position, so it gets exactly the same numbers. Somewhere, the model must let the words exchange information, so that the meaning of each word can depend on its neighbors. That is the job of attention.

There is a twist. Models that generate text, like ChatGPT, Llama, or the one in this article, read from left to right, and a word can only look at the words before it. It cannot look ahead, because when the model writes, the next words do not exist yet. So when the model reads "it", it has not seen "tired" or "wide" yet, and it cannot know who "it" is:

![The two sentences, ending with tired and with wide, as rows of tokens: under the word it, two identical strips of colored numbers; under the last word, two different strips]({{ site.baseurl }}/assets/img/how-attention-works-same-it.svg){:width="760" height="400" loading="lazy" .responsive_img}
*Inside the model, "it" is the same in both sentences; only the last word differs*

I ran both sentences through [Qwen2.5-1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B), an open model with 1.5 billion parameters, small enough to run on a laptop, with the [Hugging Face Transformers](https://huggingface.co/docs/transformers) library, which shows every percentage the model computes. In all 28 of its layers, the 1,536 numbers that describe "it" are identical in the two sentences, down to the last digit. In this kind of model, "it" does not solve the riddle. The words "tired" and "wide" solve it, because they come later and can look back at what they refer to.

If you read [How Machines Learn]({{ site.baseurl }}/how-machines-learn/), you may remember a figure where "it" looks at both "animal" and "tired". That figure comes from Google's [announcement of the Transformer](https://research.google/blog/transformer-a-novel-neural-network-architecture-for-language-understanding/) in 2017, a model whose *encoder* reads the whole sentence in both directions. Text generators keep only the decoder, and the decoder looks back only.

## How a Word Looks at the Others

Picture the word "tired" walking into a library where every earlier word of the sentence is a book. To find what it needs, it does three things:

1. **It asks a question.** "Tired" asks something like: who in this sentence can be tired?
2. **It reads every label.** Each earlier word shows a label that says what it offers. "Dog" says: an animal, the subject. "Street" says: a place.
3. **It takes a mix.** Comparing the question with each label gives every word a score. The softmax, the same function that turned logits into probabilities in [Don't Fear Intelligent Machines]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/), turns the scores into percentages that add up to 100%. Then "tired" takes from each word a share of its content, in proportion to its percentage.

![The word tired with its question, who in this sentence can be tired, compared with the label of each earlier word: dog gets 69 percent, The 13 percent, street 4 percent; the result is that tired takes 69 percent of what dog has to say]({{ site.baseurl }}/assets/img/how-attention-works-library.svg){:width="760" height="520" loading="lazy" .responsive_img}
*The questions and labels are an analogy; the percentages are real*

Researchers call the question, the label, and the content *query*, *key*, and *value*. In the model, they are not words but vectors of numbers. Nobody writes them by hand: the model learns them during training, like the weights in [How a Neural Network Learns]({{ site.baseurl }}/how-a-neural-network-learns/). Questions and labels of this kind turned out to be useful for predicting the next word, so training shaped them.

After this step, the numbers of "tired" contain 69% of what "dog" had to say. Information has moved from one word to another, and that is what attention does.

## Attention in a Real Model

Qwen2.5-1.5B has 28 layers, and each layer has 12 *attention heads*. A head is one independent copy of the mechanism above, with its own questions and labels. That makes 336 heads. One of them, head 4 of layer 10, does exactly what we described:

![The two sentences with arcs from the last word back to the earlier words: in the first, tired sends a thick arc to dog with 69 percent; in the second, wide sends its thickest arc to street with 39 percent]({{ site.baseurl }}/assets/img/how-attention-works-arrows.svg){:width="760" height="470" loading="lazy" .responsive_img}
*Change one word, and the attention moves to the right noun*

With "tired", the last word gives 69% of its attention to "dog" and 4% to "street". With "wide", it gives 39% to "street" and 3% to "dog". One word changed, and the attention moved.

The full map of the same head shows where every word of the sentence looks:

![A 12 by 12 grid for the sentence ending in tired: each row is a word, each column a word it can look at, darker cells mean more attention, and the upper right half is striped because words cannot look ahead]({{ site.baseurl }}/assets/img/how-attention-works-causal-map.svg){:width="760" height="470" loading="lazy" .responsive_img}
*Each row is a word; striped cells are the future, which a word cannot see*

Two details stand out. The upper half of the map is striped, because no word can look ahead. And the row of "it" already gives 69% to "dog", before the sentence ends. "It" makes a reasonable bet, since the subject is often the thing a sentence goes on talking about, and "tired" confirms it. In the sentence ending with "wide", "it" makes the same bet, and "wide" corrects it by looking at "street".

### Many Heads, Many Questions

A head asks one question. To understand a sentence, though, a word needs to ask several: which word comes before me, what is the subject, which noun am I talking about. This is why each layer has 12 heads. Nobody assigns their questions; training shapes them.

Here is what three heads look at in the same sentence:

![Three attention maps of the same sentence: the first head looks at the previous word, forming a diagonal; the second puts almost all its attention on the first word; the third is head 4 of layer 10, which links words to dog]({{ site.baseurl }}/assets/img/how-attention-works-heads.svg){:width="760" height="380" loading="lazy" .responsive_img}
*Three of the 336 heads, three different behaviors*

- **The first** looks at the previous word, a simple way to keep track of word order.
- **The second** looks almost only at "The", the first word. When a head finds nothing useful in the sentence, it parks its attention there.
- **The third** is the head you already know: it links the words to "dog".

No head understands the sentence on its own. The model combines the answers of all its heads, layer after layer, and that is how it ends up knowing that the one who is tired is the dog.

## Inside the Decoder

Attention is only half of each layer:

![The decoder as a stack of 28 layers: five tokens enter at the bottom as embeddings, each layer contains an attention block and a feed-forward block, a note compares each layer to a notebook that adds notes, and at the top the last token produces the next token: a period at 36 percent, a period and a new line at 16, to at 13]({{ site.baseurl }}/assets/img/how-attention-works-decoder.svg){:width="760" height="520" loading="lazy" .responsive_img}
*28 layers of "look at the others, then think alone"*

Every layer of the decoder does two things, in this order:

1. **Attention.** The words look back and gather information from each other, as you saw above, with 12 heads at the same time.
2. **Feed-forward.** Each word, alone, passes through a small neural network, the same kind of network as in [How a Neural Network Learns]({{ site.baseurl }}/how-a-neural-network-learns/). Much of what the model learned in training is stored here: facts, grammar, associations. Attention moves information between words, and the feed-forward network works on it.

Think of the numbers of each word as a page in a notebook. Every layer reads the page and adds its notes, without erasing what was there before. After 28 layers, the page of the last word holds notes about the whole sentence. As in [Don't Fear Intelligent Machines]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/), only that page goes to the unembedding matrix, which turns it into the probabilities of the next token. For our sentence, Qwen2.5-1.5B proposes a period at 36%, a period followed by a new line at 16%, " to" at 13% (as in "too tired to cross"), and a comma at 8%.

So the decoder is not a magic box. It is 28 layers of "look at the others, then think alone", repeated for every token the model writes. Llama 3.1 8B does the same with 32 layers.

## Conclusion

A word alone is ambiguous. Attention lets every word look back, ask its question, and take a mix of what the earlier words have to offer. Stacked layer after layer, it turns a list of separate words into a text whose parts know about each other.

That is also why attention changed everything in 2017, when the paper [Attention Is All You Need](https://arxiv.org/abs/1706.03762) introduced the Transformer. Before, networks read one word at a time and forgot along the way, as [How Machines Learn]({{ site.baseurl }}/how-machines-learn/) showed. With attention, every word reaches every earlier word directly, and all the words are processed in parallel. There is a price, though: every word compares itself with every word before it, so the work grows with the square of the text. Double the prompt, and the comparisons become four times as many. That is one reason why context windows have the maximum size that [Choosing and Using an AI Model]({{ site.baseurl }}/choosing-and-using-an-ai-model/) discussed, and why long prompts cost more.

In this article we covered:

- why the meaning of a word depends on the words around it, and why a decoder must resolve it in the words that come later;
- how attention works: a question, a label, and a mix, with percentages computed by the softmax;
- real attention maps from Qwen2.5-1.5B, and the many heads that look for different things;
- what is inside each layer of the decoder: attention, then a feed-forward network.

The [next part]({{ site.baseurl }}/how-a-chatbot-works/) leaves the inside of the model and looks at the application around it: how a chatbot works, before you build one in Python with LangChain.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
