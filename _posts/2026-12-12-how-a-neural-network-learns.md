---
layout: post
title: "How a Neural Network Learns: Backpropagation Explained"
seo_title: "Backpropagation Explained Without Math: How Networks Learn"
post_series_id: generative-and-agentic-ai
date: 2026-12-12
author: sasadangelo
slug: how-a-neural-network-learns
image: /assets/img/how-a-neural-network-learns-hero.svg
excerpt: "How a neural network learns to read handwritten digits, with pictures and real numbers instead of formulas: the cost, gradient descent, and backpropagation."
categories:
  - "Artificial Intelligence"
sitemap:
  lastmod: 2026-12-28
---

![How a Neural Network Learns: Backpropagation Explained]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-hero.svg){:width="760" height="400" .responsive_img}

> **This article is optional.** It goes one level deeper than the rest of the introduction and explains *how* a neural network learns. If knowing *that* it learns is enough for you, skip to the next part, [What a Large Language Model Is]({{ site.baseurl }}/what-a-large-language-model-is/). You will not miss anything you need later.

## Introduction

The [previous article]({{ site.baseurl }}/how-machines-learn/) explained that a machine learns by adjusting numbers to reduce its error, and that neural networks do it with a method called *backpropagation*. Then it stopped there, at a single sentence.

You should read this article if:

- you have read that a network "adjusts its weights" and want to know how it knows which way to adjust them;
- you want to understand how backpropagation works inside, since it is one of the cornerstones of modern AI;
- you want to see what happens inside a network while it learns.

## The Problem: Reading a Handwritten Digit

The classic first exercise in neural networks is reading handwritten digits. The data set is called *MNIST*, and Yann LeCun and his colleagues introduced it in a [1998 paper](https://doi.org/10.1109/5.726791). It holds 70,000 digits written by American high school students and Census Bureau employees, 60,000 for training and 10,000 for testing. Every image is 28 × 28 pixels in shades of grey.

![A handwritten 3 drawn as a 28 by 28 grid of grey squares, with a 5 by 5 corner zoomed in to show the ink value of each pixel as a number between 0 and 1]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-digit-pixels.svg){:width="760" height="390" loading="lazy" .responsive_img}
*A handwritten 3 from the test set: 784 pixels, each one a number*

As the [previous article]({{ site.baseurl }}/how-machines-learn/) showed, a network only understands numbers. Each pixel becomes the amount of ink it holds, from 0 (white) to 1 (full black), so the image becomes a list of 784 numbers. The network never sees a "3". It sees 784 numbers and must answer with a digit.

## The Network: 784 → 16 → 16 → 10

### Network Topology

The network in this article has four layers:

- an *input layer* of 784 neurons, one per pixel;
- two *hidden layers* of 16 neurons each;
- an *output layer* of 10 neurons, one per digit. The brightest one is the answer.

![A neural network with 784 input neurons, two hidden layers of 16 neurons, and 10 output neurons labelled 0 to 9, with the number of weights between each pair of layers]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-network.svg){:width="760" height="450" loading="lazy" .responsive_img}
*Every connection has a weight and every neuron has a bias: 13,002 numbers in total*

Each neuron multiplies its inputs by its weights, adds its *bias*, and squeezes the result into a value between 0 and 1: how brightly it lights up. Connections and biases add up to 13,002 numbers, and **training means finding good values for them**.

The input and output layers are fixed by the problem: one neuron per pixel, one per digit. The hidden layers are a design choice. To see what that choice changes, I trained the same network in different shapes, with the same images and the same 30 passes over them.

### Why Two Hidden Layers?

The first question is how many hidden layers to use:

| **Hidden layers** | **Numbers to learn** | **Test digits recognized** |
|---|---|---|
| none | 7,850 | 92.1% |
| one, of 16 neurons | 12,730 | 94.2% |
| **two, of 16 neurons** | **13,002** | **94.9%** |
| three, of 16 neurons | 13,274 | 94.1% |
| four, of 16 neurons | 13,546 | 93.6% |

Without hidden layers, the network can only draw straight boundaries, the limit the [previous article]({{ site.baseurl }}/how-machines-learn/) showed with a single neuron, and it stops at 92%. One hidden layer helps, and two help a little more. After that, the results get worse.

The training signal travels backward through the layers, as you will see in this article, and with this simple kind of neuron it gets weaker at every layer it crosses. After one pass over the images, the network with four hidden layers recognized only 29% of the digits, against 92% for the one with two. Modern networks with hundreds of layers use different neurons and other tricks to keep that signal alive.

### Why 16 Neurons per Layer?

The second question is how many neurons to put in each of the two hidden layers:

| **Neurons per hidden layer** | **Numbers to learn** | **Test digits recognized** | **Training time** |
|---|---|---|---|
| **16** | **13,002** | **94.9%** | **9 s** |
| 32 | 26,506 | 96.9% | 12 s |
| 64 | 55,050 | 97.7% | 17 s |
| 128 | 118,282 | 98.0% | 25 s |
| 256 | 269,322 | 98.2% | 49 s |
| 512 | 669,706 | 98.2% | 90 s |

More neurons means more precision, but each step is worth less than the one before. Going from 16 to 32 neurons cuts the mistakes from about 510 to about 310 out of 10,000. Going from 256 to 512 cuts nothing, while the numbers to learn and the training time keep growing. The big networks also start to memorize: they recognize 99.7% of the images they trained on, but only 98.2% of new ones. Past a certain size, a bigger network costs more and gives nothing back.

So 16 is not the best choice for precision: 128 would do better. It is the best choice for this article, because 16 neurons are small enough to draw, and later we will watch every one of them while the network learns. The way the network learns is the same at any size.

## The First Guess

Training starts from random numbers. Give the untrained network the 3 above, and this is its answer:

![Bar chart of the ten outputs of the untrained network for a handwritten 3: the output for 4 is the highest at 0.83, the output for 3 is 0.13, and a penalty column adds up to a cost of 2.96]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-first-guess.svg){:width="760" height="450" loading="lazy" .responsive_img}
*The untrained network says 4. The output for 3 is one of the lowest*

The brightest output is 4, at 0.83. The output for 3, the right answer, is at 0.13. The guess is wrong, which is what you expect from random numbers.

It gets worse. The same network gives almost the same answer to every image you show it:

![Six handwritten digits, 3, 7, 2, 1, 0, and 4, each with a small bar chart of the untrained network's outputs: the six charts are almost identical and the output for 4 is always the highest]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-same-answer.svg){:width="760" height="330" loading="lazy" .responsive_img}
*Six different digits, six almost identical answers*

A 7, a 2, a 1, a 0, and a 4 all get the same answer: 4, at 0.82 or 0.83. With random weights, the network is not looking at the picture in any useful way. It needs a signal that tells it how wrong it is.

### Measuring How Wrong It Is: the Cost

The right answer for a 3 is easy to write down: the output for 3 should be 1, and the other nine should be 0. Computing the cost takes three steps:

1. **Measure the gap** between what the network said and what it should have said. For the nine wrong digits, the gap is the output itself: the 4 says 0.83 and should say 0, so its gap is 0.83. For the 3, the gap is 1 minus the output: it says 0.13 and should say 1, so its gap is 0.87.
2. **Square each gap**, that is, multiply it by itself. The 3 gets 0.87 × 0.87 = 0.76, the 4 gets 0.83 × 0.83 = 0.69. Squaring makes big mistakes count much more than small ones: a gap of 0.1 costs 0.01, a gap of 0.9 costs 0.81. It also makes every penalty positive, so a value that is too high and one that is too low cannot cancel each other out.
3. **Add up** the ten squared gaps.

For this 3, the total is 2.96. That number is the *cost* of the answer. A perfect answer costs 0. The cost of the whole network is the average over all 60,000 training images, and for the untrained network it is 2.40.

> The cost turns the question "how wrong is the network?" into a single number. Training means making that number as small as possible.

## Walking Downhill

The [previous article]({{ site.baseurl }}/how-machines-learn/) trained a line with only two numbers. For each number, the machine asked: if I change it a little, does the error go up or down? Then it moved a small step downhill and repeated. That is *gradient descent*, and it works the same way with 13,002 numbers.

Picture a network with only two weights. Every pair of values is a point on the ground, like the coordinates on a map, and the cost of that pair is the altitude at that point. Together, all the pairs draw a landscape of hills and valleys:

![A 3D landscape of the cost over two weights, with high yellow ridges and deep blue valleys: a ball starts high on the left, follows the slope past a smaller valley, and stops at the bottom of the deepest valley]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-valley.svg){:width="760" height="460" loading="lazy" .responsive_img}
*Gradient descent on two weights: feel the slope, step down, repeat*

The machine cannot see the landscape. It can only feel the slope where it stands, like a hiker in the fog. Wherever the ground goes down most steeply, it steps that way. Steep slopes produce bigger steps. As the ground flattens near the bottom, the steps shrink. It may end up in a smaller valley instead of the lowest one. With thousands of numbers, though, the valleys it finds are good enough in practice.

With 13,002 numbers, the landscape has 13,002 directions instead of two, which nobody can draw, but the idea does not change. For each number, the machine needs to know two things: whether nudging it up raises or lowers the cost, and by how much. That list of 13,002 directions is called the *gradient*.

Here is the hard part. The naive way to find the gradient is to nudge each number in turn and re-measure the cost: 13,002 full runs of the network over all the images, for a single step. For a language model with billions of numbers, that would never finish. **Backpropagation computes all the directions at once, in a single backward pass through the network, for only a few times the work of computing the guess.** That is why it matters so much.

## Backpropagation: Following the Blame

Think of a project that failed. A good manager does not punish the whole company equally. They start from the result and trace the responsibility back: which team delivered the part that broke, which inputs that team received, and from whom. Each person then corrects their work in proportion to their share of the problem. Backpropagation does the same with the network's error, one layer at a time, starting from the output.

### What the Output Layer Wants

Start from the answer. For our 3, the output for 3 should be brighter, and all the others should be dimmer:

![The ten output neurons of the untrained network with arrows showing the nudge each one needs: a long green arrow to make 3 brighter, long red arrows to make 4, 9, and 7 dimmer, and short arrows for the others]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-wishes.svg){:width="760" height="420" loading="lazy" .responsive_img}
*Each output gets a nudge, and the size of the nudge follows the size of the gap*

The nudges are not equal. The output for 4 is at 0.83 and should be 0, so it needs a strong push down. The output for 0 is already at 0.10 and needs almost nothing. The output for 3 needs the strongest push of all, upward.

### Three Ways to Make a Neuron Brighter

Take the neuron for 3. How bright it gets depends on three things: its own bias, the weights of its connections, and how bright the neurons of the previous layer are. So there are three ways to make it brighter:

![Three panels showing the neuron for 3 connected to five neurons of the previous layer: in the first the bias goes up, in the second the links from the brightest neurons get the thickest lines, in the third the previous neurons get up and down triangles that are passed back]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-three-ways.svg){:width="760" height="390" loading="lazy" .responsive_img}
*Bias, weights, and the previous layer: three levers for the same neuron*

1. **Raise its bias.** The bias is the neuron's starting level. Push it up, and the neuron lights up more for every image.
2. **Change its weights.** Here there is a subtle point. A connection coming from a dark neuron carries almost nothing, so changing its weight changes almost nothing. A connection from a bright neuron carries a lot, so its weight gets the biggest change. Neuroscientists have a phrase for a similar idea: *neurons that fire together wire together*.
3. **Change the previous layer.** If a neuron of the previous layer has a positive connection to the 3, making it brighter would help. If the connection is negative, making it dimmer would help. But the network cannot set a neuron's brightness directly: that brightness is computed from the layer before. So this third lever becomes a *wish*, sent back to the previous layer.

### The Wishes Travel Backward

The other nine outputs have wishes too. Backpropagation adds them all up and gets one wish for each neuron of the second hidden layer. That layer then does what the output layer did: it moves its weights and biases a little and passes its own wishes one layer further back. The process stops at the input, because nobody can change the pixels.

![Four boxes for the input, the two hidden layers, and the output: a blue arrow runs forward from input to output, an orange arrow runs backward, and each neuron of the hidden layers carries a green up triangle or a red down triangle]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-backward-pass.svg){:width="760" height="450" loading="lazy" .responsive_img}
*Forward, the image becomes a guess. Backward, the error becomes wishes, layer by layer*

That is where the name comes from: the error *propagates backward*, and each of the 13,002 numbers moves in proportion to its share of the blame.

## Many Examples, One Step

The wishes of a single 3 would teach the network to see a 3 everywhere. So the training takes a small batch of images (10 here), averages their wishes, and takes one step. With 60,000 training images, that is 6,000 steps for one full pass, which is called an *epoch*.

![Ten handwritten digits from 0 to 9, each with a small orange arrow pointing in a different direction, and one green arrow below showing their average, the actual step]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-batches.svg){:width="760" height="360" loading="lazy" .responsive_img}
*Each image pulls in its own direction; the step follows the average of the batch*

## Watching It Learn

Here is our 3, seen from inside the network during the real training: 30 epochs, 180,000 steps, about ten seconds on a laptop. Every frame is a snapshot of that run:

![Animation of the network looking at the handwritten 3 during training: at first the output for 4 is the brightest, then the links between the layers take on blue and red colours, the green and red triangles of the wishes shrink, and the output for 3 rises to 1.00, while five tracked weights and biases change value]({{ site.baseurl }}/assets/img/how-a-neural-network-learns-training.webp){:width="760" height="560" loading="lazy" .responsive_img}
*From the first random guess to 30 epochs: the same 3, seen from inside*

At the start, the output for 4 is the brightest. Step after step, the weights and biases change (the boxes at the bottom follow five of them), the wishes shrink, and the 3 takes the place of the 4. At the end, the network says 3 with 0.998, and it recognizes 94.9% of the 10,000 test images it never saw during training.

The network has the same layers and the same 13,002 slots as at the start. Only the numbers inside the slots have changed.

## From 13,002 Numbers to Billions

Backpropagation was made famous in 1986 by David Rumelhart, Geoffrey Hinton, and Ronald Williams, in a [paper in Nature](https://www.nature.com/articles/323533a0). It is still how almost every neural network is trained, including large language models. Hinton shared the [2024 Nobel Prize in Physics](https://www.nobelprize.org/prizes/physics/2024/press-release/) for his work on neural networks.

The scale is different, the idea is the same. A model like Llama 3.1 8B has about 8 billion numbers instead of 13,002, spread over 32 layers. What changes is where the right answers come from.

### Any Book Is a Teacher

For the digits, someone had to write the right answer next to every image. Nobody could do that for the text a language model reads, and nobody has to: the right answer is already in the text. Take any book, show the network how a sentence begins, and cover the next word. This is the opening of *Robinson Crusoe*, the example of the [previous article]({{ site.baseurl }}/how-machines-learn/):

| **What the network sees** | **The right answer** |
|---|---|
| I was born in the year | 1632 |
| I was born in the year 1632, in the | city |
| I was born in the year 1632, in the city of | York |

The network guesses, you uncover the word, and the book tells you whether the guess was right. Then you slide one word forward and do it again. It is still supervised learning, because every example has a right answer, but the answers come from the text itself and not from a person. That is why it is called *self-supervised learning*.

The rest works like the digits:

1. **The guess.** Instead of ten outputs, one per digit, the model has one for each token it knows, that is, each word or piece of a word: 128,256 for Llama 3.1. [Don't Fear Intelligent Machines, Work with Them]({{ site.baseurl }}/dont-fear-intelligent-machines-work-with-them/) follows one of these guesses step by step.
2. **The cost.** The right answer is 1 for *York* and 0 for everything else. The formula is not the sum of squares we used for the digits, but it plays the same role: the less probability the model gave to the right token, the higher the cost.
3. **The blame.** Backpropagation sends the error back through the 32 layers, and gradient descent moves the 8 billion numbers a small step downhill. Next time, *York* is a little more likely.

Then it repeats, for trillions of tokens.

> With digits, people supply the right answers. With text, the next word does.

Nobody computes these steps by hand. Libraries such as PyTorch and TensorFlow build the backward pass automatically from the forward one, so the people who design a network only describe how the guess is computed.

## Conclusion

A neural network learns by measuring how wrong it is and then sharing the blame. The cost turns the error into one number, backpropagation traces that number back through the layers to find each weight's share, and gradient descent moves every weight a small step downhill. Repeat that hundreds of thousands of times and a pile of random numbers learns to read handwriting, or to write text. To see the same ideas in motion, watch the 3Blue1Brown [series on neural networks](https://www.youtube.com/watch?v=aircAruvnKk&list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi).

In this article we covered:

- how an image becomes 784 numbers, and a network becomes 13,002 numbers to learn;
- the cost, which measures in one number how wrong the network is;
- gradient descent, the walk downhill on the cost;
- backpropagation, which sends the error backward as wishes, layer by layer;
- batches and epochs, and a real training run where a random guess becomes the right answer;
- how a language model trains the same way on any book, with the next word as the right answer.

The [next article]({{ site.baseurl }}/what-a-large-language-model-is/) leaves digits behind and moves to language: what a large language model is, what is inside the files you download, and why a chatbot seems to remember what you told it.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
