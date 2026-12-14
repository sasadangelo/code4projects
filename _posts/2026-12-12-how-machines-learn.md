---
layout: post
title: "How Machines Learn: From a Straight Line to a Neural Network"
seo_title: "How Machines Learn: A Beginner's Guide to Neural Networks"
post_series_id: generative-and-agentic-ai
date: 2026-12-12
author: sasadangelo
slug: how-machines-learn
image: /assets/img/how-machines-learn-hero.svg
excerpt: "How a machine learns from examples, explained without math: a line through house prices, dogs vs muffins, neurons, networks, and the road to attention."
categories:
  - "Artificial Intelligence"
---

![How Machines Learn: From a Straight Line to a Neural Network]({{ site.baseurl }}/assets/img/how-machines-learn-hero.svg){:width="760" height="400" .responsive_img}

## Introduction

"The machine learns" is one of the most repeated phrases about AI, and one of the least explained. What really happens is less mysterious and more interesting: the machine adjusts a set of numbers, a little at a time, until its answers stop being wrong.

The [previous article]({{ site.baseurl }}/what-ai-really-is/) drew the map of the field. This one walks into machine learning, starting from a straight line and building up, one example at a time, to the neural networks behind today's language models.

You should read this article if:

- you want to understand what "training a model" means without studying statistics;
- you have heard that neural networks are "inspired by the brain" and want to know what they really compute;
- you want to know why the 2017 attention mechanism mattered so much for language.

## Programming vs Learning

In traditional programming, a developer writes the rules: "if the subject contains *winner* and the sender is unknown, then it is spam". Machine learning turns this around: you give the computer thousands of emails already marked as spam or not spam, and it finds the rules by itself. It is the difference between handing a child a manual on dogs and showing them a hundred dogs.

This is called *supervised learning*, because every example comes with the right answer. The examples are split into a **training set**, which the machine learns from, and a **test set**, kept aside to check at the end that it learned something general instead of memorizing the examples, like a student tested on this year's exam rather than last year's.

## Regression: Learning a Line from House Prices

Imagine you want to estimate the price of an apartment from its distance from the city center. You collect a few real sales:

| **Distance from the center (km)** | **Price (thousands of euros)** |
|---|---|
| 1 | 880 |
| 2 | 800 |
| 5 | 690 |
| 10 | 540 |
| 15 | 350 |
| 20 | 210 |

If you draw these points on a chart, they lie almost on a straight line going down: the farther from the center, the cheaper the apartment. The problem of predicting a number from other numbers is called *regression*, and the simplest model for it is a line:

> price = a × distance + b

The line has two numbers that define it. `a` is the slope, how much the price changes for each extra kilometer. `b` is where the line starts, the price at distance zero. Learning, here, means finding the values of `a` and `b` that make the line pass as close as possible to the points.

### Start from a Random Line

The machine does not know the answer, so it starts with a guess. Let's say `a = 10` and `b = 300`. That line goes *up*, which is the opposite of the truth: it predicts that an apartment 20 km away costs 500 thousand euros and one in the center costs 310 thousand. On average, its predictions are wrong by 320 thousand euros.

![The six apartments with a random starting line that goes up, and red segments showing the error on each apartment]({{ site.baseurl }}/assets/img/how-machines-learn-regression-start.svg){:width="760" height="400" loading="lazy" .responsive_img}
*A random starting line: every red segment is an error*

That number, the average distance between the line and the points, is the *error*. It is what the machine tries to reduce.

### Reduce the Error, One Small Step at a Time

The machine now asks a simple question for each of its two numbers: if I change `a` a little, does the error go up or down? Same for `b`. Then it moves both numbers a small step in the direction that reduces the error, and repeats. This procedure is called *gradient descent*, and it is like walking downhill in the fog: you cannot see the bottom of the valley, but you can always feel which way the ground slopes under your feet.

Here is what happens when I run it on the six apartments above:

| **Steps** | **a** | **b** | **Average error (thousands of euros)** |
|---|---|---|---|
| Start | 10.0 | 300 | 320 |
| 100 | -4.1 | 452 | 229 |
| 500 | -25.4 | 754 | 68 |
| 1,000 | -32.4 | 854 | 17 |
| 5,000 | -34.4 | 882 | 17 |

![The line after 0, 100, and 500 steps of gradient descent, rotating down toward the data points]({{ site.baseurl }}/assets/img/how-machines-learn-regression-steps.svg){:width="760" height="400" loading="lazy" .responsive_img}
*Each step moves the line closer to the points*

After about a thousand steps the line settles at `a = -34.4` and `b = 882`: every kilometer from the center costs about 34 thousand euros. It cannot get closer, because real prices are never perfectly on a line. And now the model is useful: for an apartment 8 km from the center, which was not in the data, it predicts about 607 thousand euros. That is the point of learning, answering about cases the machine has never seen.

Each pass over the whole training set is called an *epoch*. When the data set is too large, every step uses a small group of examples, a *batch*, and is called an *iteration*.

> Training a model means adjusting its numbers, step by step, until the error on the examples is as small as possible.

Every model in this series, including the ones behind ChatGPT, learns this way. Our line has two numbers to adjust; a large language model has billions.

![The final line through the six apartments, with a = -34.4 and b = 882, predicting about 607 thousand euros for an apartment 8 km from the center]({{ site.baseurl }}/assets/img/how-machines-learn-regression-final.svg){:width="760" height="400" loading="lazy" .responsive_img}
*The trained model: one line that prices apartments it has never seen*

## Classification: Dogs or Muffins?

Regression predicts a number. Many problems need a category instead, such as spam or not spam, or dog or muffin: this is called *classification*. In 2016, the artist Karen Zack posted a famous set of photos that shows how hard the second one can be.

![A grid of sixteen photos mixing chihuahua faces and blueberry muffins that look surprisingly alike]({{ site.baseurl }}/assets/img/how-machines-learn-chihuahua-or-muffin.webp){:width="554" height="558" loading="lazy" .responsive_img}
*Chihuahua or muffin? Photo grid by Karen Zack (@teenybiscuit), 2016*

Let's simplify and measure only height and width. Muffins are small, about 5 to 8 cm, and most dogs are much bigger, so on a chart the muffins form a cluster near the corner and a line separates them from the dogs. The machine learns where to draw that line as it did with house prices, moving it step by step to reduce the wrong answers.

Then a chihuahua puppy, about 9 cm tall, lands on the muffin side. Two measurements are not enough: you need more *features*, such as edges, texture, or a nose. And a photo is tens of thousands of colored dots: nobody can write by hand which combinations mean "dog". We need a model that finds its own features, and that model is the neural network.

![Scatter chart of height and width separating muffins from dogs with a learned boundary, and a chihuahua puppy that falls on the muffin side]({{ site.baseurl }}/assets/img/how-machines-learn-classification.svg){:width="760" height="420" loading="lazy" .responsive_img}
*Two features separate most examples, but not the hard ones*

## What Is a Neuron?

An artificial neuron is the smallest unit of a neural network, and it does something very modest:

1. It receives a few numbers as input.
2. It multiplies each input by a number called a **weight**, which says how important that input is.
3. It adds all the results together, plus one extra number called the **bias**, which shifts the result up or down.
4. It passes the total through an **activation function**, which decides how strongly the neuron "fires". A common one, called ReLU, keeps positive numbers and turns negative numbers into zero.

![An artificial neuron: inputs multiplied by weights, summed with a bias, passed through a ReLU activation to produce an output]({{ site.baseurl }}/assets/img/how-machines-learn-neuron.svg){:width="760" height="360" loading="lazy" .responsive_img}
*An artificial neuron: weights, bias, and activation*

Imagine a neuron that tries to answer "is this a dog?" from two inputs, height and the presence of a nose. It might learn a small weight for height and a large weight for the nose: the nose is the better clue. The bias decides how much evidence is needed before the neuron says yes.

The weights and the bias of a neuron are exactly like `a` and `b` in our house price line: numbers that start random and are adjusted during training. Together, they are called the **parameters** of the model. When you read that a model has "7 billion parameters", these are the numbers being counted.

### What One Neuron Cannot Do

A single neuron, whatever its weights, can only draw one straight line and put everything on one side or the other. Problems where one line is enough to separate the two groups are called *linearly separable*. Most dogs and muffins were: height and width, one line, done.

Some very simple problems are not. The classic example is **XOR**, which stands for "exclusive or". Think of a staircase light with a switch at the bottom and another at the top. Flipping either switch changes the light, so the light is on when exactly one switch is up, and off when both are up or both are down:

| **Bottom switch** | **Top switch** | **Light** |
|---|---|---|
| down | down | off |
| up | down | on |
| down | up | on |
| up | up | off |

Put the four cases on a chart, and the two "on" cases sit on opposite corners. No straight line can put both of them on one side and both "off" cases on the other. A single neuron cannot learn the rule of a staircase light. This is the limit that Marvin Minsky and Seymour Papert pointed out in 1969, and, as you saw in the [previous article]({{ site.baseurl }}/what-ai-really-is/), it contributed to the first AI winter.

![Three charts with four points each: one straight line separates the on and off cases for AND and for OR, while XOR needs two lines because its on cases sit on opposite corners]({{ site.baseurl }}/assets/img/how-machines-learn-xor.svg){:width="760" height="340" loading="lazy" .responsive_img}
*One line is enough for AND and OR; XOR needs two, and so two neurons*

The way out is to use more than one neuron. A first neuron learns "at least one switch is up" (OR). A second one learns "both switches are up" (AND). A third neuron combines them: the light is on when the first says yes and the second says no. Two lines instead of one, and the problem is solved. Stacking neurons this way, and training them with the backpropagation method published in 1986, got neural networks out of the dead end of the 1960s. The networks of the 1980s had only a few layers, though: really deep networks arrived in the 2010s, when large data sets and GPUs made them trainable.

## From One Neuron to a Network

One neuron can only draw one straight boundary. Real problems need more, so neurons are arranged in **layers**:

- the **input layer** receives the data, for example the color values of every dot in an image;
- one or more **hidden layers** combine the inputs into more and more useful features;
- the **output layer** gives the answer, for example two numbers: how likely it is a dog, and how likely it is a muffin.

Every neuron in a layer is connected to every neuron in the next one, and each connection has its own weight. In an image classifier, the first hidden layer typically learns to detect edges, the next one learns shapes built from edges, and a deeper one learns parts such as eyes or noses. Nobody programs those features. They emerge from training, because they turn out to be useful for reducing the error. A network with many hidden layers is a *deep* network, which is where the name deep learning comes from.

![A neural network with an input layer, two hidden layers, and an output layer that answers dog 0.93 and muffin 0.07]({{ site.baseurl }}/assets/img/how-machines-learn-network.svg){:width="760" height="420" loading="lazy" .responsive_img}
*Layers of neurons; every connection is a weight*

### Why Layers Draw Curves

Remember the XOR switches: one neuron draws one line, and a second layer can combine several lines. The same trick scales up. Imagine a group of green points in the middle of a chart, surrounded by a ring of orange points. No straight line can separate them, wherever you draw it.

Give the network a hidden layer of three neurons, and each one draws a line. The output neuron combines them: "green if the point is on the inner side of all three lines". The three lines form a triangle around the green points, and most of them are now classified correctly. With six neurons you get a hexagon, and with many neurons, a shape so close to a circle that the corners disappear. It is like drawing a circle using only straight sticks: with enough sticks, nobody can tell.

![Three charts with green points in the middle and orange points around them: one line fails, three lines form a triangle, and many lines form a circle around the green points]({{ site.baseurl }}/assets/img/how-machines-learn-curved-boundary.svg){:width="760" height="350" loading="lazy" .responsive_img}
*Every hidden neuron adds a line; together they bend the boundary*

Add more layers, and the network can combine shapes into more shapes: two separate islands, a spiral, the outline of a face. This is why deep networks can separate dogs from muffins even when no simple rule exists. You can watch it happen in the [TensorFlow Playground](https://playground.tensorflow.org/), a free page in your browser where you add neurons and layers with a click and see the boundary bend while the network trains.

### It Is All Numbers

Here is the most important fact about neural networks, and the one that surprises people the most: **a neural network only understands numbers.** It does not see a photo, it sees a long list of numbers, one for the brightness of each dot. It does not read text either, as you will see in a moment.

And what a layer computes is a very regular operation. Suppose a layer has two neurons and receives two inputs, `0.8` and `0.3`:

| | **Weight for input 1** | **Weight for input 2** | **Bias** | **Result** |
|---|---|---|---|---|
| **Neuron 1** | 0.5 | -1.0 | 0.1 | 0.5 × 0.8 − 1.0 × 0.3 + 0.1 = **0.2** |
| **Neuron 2** | 1.2 | 0.4 | -0.2 | 1.2 × 0.8 + 0.4 × 0.3 − 0.2 = **0.88** |

That table of weights is a *matrix*, and computing a whole layer at once is a *matrix multiplication*. A large model does the same with tables of thousands of rows and columns: no hidden understanding, only multiplications and additions, repeated billions of times. This is also why AI runs on graphics cards, built to do this kind of calculation in parallel for video games.

Training works like training our line, on a larger scale: the network makes a prediction, the error is measured, and the 1986 [*backpropagation*](https://www.nature.com/articles/323533a0) method computes how much each weight contributed to it, from the last layer back to the first, so that every weight can move a small step in the right direction. Libraries such as PyTorch and TensorFlow do all of this for you. To see how it works, step by step, read the optional [How a Neural Network Learns: Backpropagation Explained]({{ site.baseurl }}/how-a-neural-network-learns/).

## Text Is Numbers Too

If a network only understands numbers, how can it work with text? By turning the text into numbers first. In the simplest version, every word gets an index, like the entries of a numbered dictionary. Take the opening of *Robinson Crusoe*, [free on Project Gutenberg](https://www.gutenberg.org/ebooks/521):

> I was born in the year 1632, in the city of York, of a good family…

If *I* is 12, *was* is 57, *born* is 803, *in* is 9, *the* is 4, and *year* is 911, the network receives:

> I was born in the year → 12, 57, 803, 9, 4, 911

![The words I was born in the year become the numbers 12, 57, 803, 9, 4, 911 through a dictionary; the network produces one score per word, and the highest, 1632, is turned back into a word]({{ site.baseurl }}/assets/img/how-machines-learn-text-to-numbers.svg){:width="760" height="336" loading="lazy" .responsive_img}
*Words become numbers on the way in, and numbers become words on the way out*

It multiplies and adds these numbers through its layers and produces one score for every word in the vocabulary; the program picks the highest and looks it up in the same dictionary. The network never sees a letter, and never writes one. Modern systems cut words into smaller pieces, as [What a Large Language Model Is]({{ site.baseurl }}/what-a-large-language-model-is/) shows, but the principle is the same.

## Every Book Is a Training Set

Supervised learning needs examples with the right answer, and for house prices or dogs and muffins someone had to collect those answers. Text has a remarkable property: the right answer is already in it.

Ask the network to predict the word that comes next, and any sentence becomes many training examples. The input is the beginning of the sentence, and the expected answer is the word that follows:

| **Input** | **Expected next word** |
|---|---|
| I was born in the year | 1632 |
| I was born in the year 1632, in the | city |
| I was born in the year 1632, in the city of | York |
| I was born in the year 1632, in the city of York, of a | good |
| I was born in the year 1632, in the city of York, of a good | family |

The training works exactly like the house price line. The network guesses the next word, the error is measured, and the weights move a small step to make the right word a little more likely next time. The only difference is that nobody had to label anything: the text supplies its own answers. Researchers call this *self-supervised learning*, and it turns every book, article, and web page into free training data.

Train a network to predict the next word on enough text, and to do it well it has to learn grammar, facts, and a surprising amount about how the world works. To guess that the word after "the capital of France is" is *Paris*, it must, in some form, have learned where Paris is.

> Hold on to this idea. It is, in essence, how the models behind ChatGPT are trained.

## Why Simple Networks Were Not Enough

Predicting the next word sounds simple, but the networks of the 1990s and 2000s struggled with it, for a practical reason: a basic network has a fixed number of inputs, and sentences have any length.

The first answer was the **recurrent neural network** (RNN). It reads a sentence one word at a time and keeps a small internal memory that it updates after each word, like a person reading through a keyhole and taking notes. The problem is that the notes fade: by the end of a long sentence, the beginning is mostly forgotten. In 1997, Sepp Hochreiter and Jürgen Schmidhuber introduced the **LSTM** (Long Short-Term Memory), an RNN with a better note-taking system that decides what to keep and what to forget. LSTMs powered machine translation and speech recognition for years.

![A recurrent network reads The animal didn't cross the street because it one word at a time, passing a memory from step to step in which the word animal slowly fades, so that at it the network no longer knows what it refers to]({{ site.baseurl }}/assets/img/how-machines-learn-rnn.svg){:width="760" height="330" loading="lazy" .responsive_img}
*A recurrent network reads through a keyhole, and its notes fade*

In the 2010s, the deep learning boom brought more data and GPUs, and each kind of data found its network. Images went to **convolutional networks** (CNNs), which look at small patches of the picture and combine them, and those are the networks that won ImageNet in 2012. Speech and text went to LSTMs.

But LSTMs still had two limits. They read one word at a time, so they could not take advantage of a GPU's ability to do thousands of calculations in parallel, and training them on very large amounts of text was too slow. And their memory, while better, still faded over long passages.

## Attention: Look at All the Words at Once

Read this sentence:

> The animal didn't cross the street because it was too tired.

What does *it* refer to? You know immediately that it is the animal, not the street, because streets do not get tired. To understand *it*, you looked back at the other words and picked the one that mattered. If the sentence ended with "because it was too wide", you would pick *street* instead.

This is exactly what the *attention* mechanism does, and this example comes from Google's own [announcement of the Transformer](https://research.google/blog/transformer-a-novel-neural-network-architecture-for-language-understanding/) in 2017. Instead of reading word by word and taking notes, the network looks at all the words of the text at the same time, and for every word it computes how much attention to pay to each of the others. *It* pays a lot of attention to *animal* and to *tired*, and little to *street*.

![Attention arcs from the word it: in the first sentence it points to animal and tired, in the second, ending with wide, it points to street]({{ site.baseurl }}/assets/img/how-machines-learn-attention.svg){:width="760" height="340" loading="lazy" .responsive_img}
*Change one word, and the attention moves*

Two things changed with attention:

- **No more fading memory.** Every word can look directly at every other word, no matter how far apart they are in the text.
- **Training in parallel.** Since there is no word-by-word reading, all the words of a text are processed at the same time. GPUs could finally be used at full power, and networks could be trained on far more text than before.

The 2017 paper, *Attention Is All You Need*, built a complete network out of attention and called it the **Transformer**. The title was a provocation: no recurrence, no keyhole, only attention. Combine the Transformer with the next-word training you saw on *Robinson Crusoe*, scale it up to billions of parameters and a large part of the internet, and you get a large language model. If you are a developer and want to use one from Python, the [LangChain chatbot series]({{ site.baseurl }}/build-your-own-llm-chatbot-with-python-and-langchain-part-1/) shows how.

## Conclusion

A machine learns by adjusting numbers to reduce its error on examples, whether they describe a line through house prices or billions of connections in a network. Everything a network sees and computes is numbers, and attention, in 2017, let it read a whole text at once.

In this article we covered:

- how learning from examples differs from programming rules, with regression and classification;
- the neuron, its parameters, and why one neuron cannot learn XOR while a network of them can;
- why text must become numbers, and how predicting the next word turns any book into training data;
- the road from recurrent networks to attention and the Transformer.

If you want to see how a network learns in detail, the optional [How a Neural Network Learns: Backpropagation Explained]({{ site.baseurl }}/how-a-neural-network-learns/) follows a real network while it learns to read handwritten digits. Otherwise, [What a Large Language Model Is]({{ site.baseurl }}/what-a-large-language-model-is/) takes the last step: what a large language model is, what is inside the files you download, and why a chatbot seems to remember what you told it.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
