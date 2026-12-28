---
video: how-a-neural-network-learns
posts: [how-a-neural-network-learns, how-machines-learn]
language: en
status: approved
---

# How a Neural Network Learns: Backpropagation Explained

## Long

### 1. Who is to blame?
> A network of dots gives a wrong answer: a handwritten 3 goes in, "4" comes out in red. Thousands of small numbers light up between the layers, each with a question mark. Then "backpropagation", and a small label: "optional deep dive".
A neural network looks at a 3, and says: it's a 4.
Inside, there are thousands of numbers. In a language model, billions.
Which ones are to blame? And how much should each one change?
Almost all of modern AI depends on the answer.
It has a scary name: backpropagation. But the idea is simple.
It's about sharing the blame.
Before we open a language model, let's look at how a network really learns.
It's an optional deep dive, with no formulas.

### 2. A 3 is 784 numbers
> The post's digit: the 3 on its 28 × 28 grid, a corner zoomed in with the ink values. The grid unrolls into a long column: "784 numbers". "MNIST, 1998: 70,000 digits".
Here's the 3, written by hand.
It's a small image, 28 pixels by 28.
For each pixel, we write down how much ink it holds.
Zero is white. One is black.
So the network never sees a 3. It sees 784 numbers.
And from those, it has to say which digit it is.

### 3. 13,002 numbers to find
> The post's network, layer by layer: 784, 16, 16, 10. The ten outputs labelled 0 to 9, the brightest is the answer. The connections light up, then the counter rolls to 13,002.
This is our network.
On one side, 784 inputs, one for each pixel.
On the other, ten outputs, one for each digit. The brightest one is the answer.
In between, two hidden layers, of 16 neurons each.
Every connection has a weight. Every neuron has a bias.
In total, 13,002 numbers.
Training means finding good values for them.
And we start with random ones.

### 4. How wrong is it?
> The ten output bars of the untrained network: 4 at 0.83, 3 at 0.13. Beside them the right answer: 1 for the 3, 0 for the others. Two worked examples, large, one step at a time: the 0 (0.10 − 0 = 0.10, then 0.10 × 0.10 = 0.01) and the 3 (1 − 0.13 = 0.87, then 0.87 × 0.87 = 0.76), each filling its row in the columns "gap" and "gap × gap". Then the other rows, and only at the end the sum: "cost 2.96". "A perfect answer: 0".
So the first guess is nonsense.
It says 4, with 0.83. The 3, the right answer, gets only 0.13.
But we know what it should have said.
One for the 3, and zero for all the others.
So, digit by digit, we measure the gap between the two.
Take the zero. The network says 0.10, and it should say zero.
The gap is 0.10.
Then we multiply the gap by itself: 0.10 times 0.10 is 0.01. Almost nothing.
Now the 3. The network says 0.13, but it should say one.
One minus 0.13: the gap is 0.87.
Multiplied by itself, that's 0.76. A big penalty.
Why multiply? Because big mistakes then count much more than small ones.
And too high or too low, the penalty is always positive, so mistakes can't cancel out.
We do the same for the other eight digits, and only then we add them all up.
The result is a single number: the cost. Here, it's 2.96.
A perfect answer would cost zero.
Now learning has a clear goal: make that number smaller.

### 5. Downhill, in 13,002 directions
> The post's 3D landscape: the ball rolls down to the valley. Then the count of directions: 2, then 13,002. "Nudge one number, measure again": a counter 1, 2, 3… of 13,002 for a single step, crossed out.
In the last episode, we walked downhill in the fog, with two numbers.
Here it's the same, but in 13,002 directions.
For each number, we need to know: up or down, and how much?
We could try them one by one.
Nudge a number, run the network on all the images, and see if the cost goes down.
But that's 13,002 full runs, just to take one step.
With billions of numbers, it would never finish.
Backpropagation finds all the directions at once,
in a single trip backward through the network.

### 6. Sharing the blame
> A project that failed: a box at the end, the teams behind it, the blame traced back with thicker or thinner lines. Then the ten outputs with the post's arrows: 3 up, long and green; 4 down, long and red; 0 almost nothing.
Think of a project that failed.
A good manager doesn't blame everyone equally.
They start from the result, and trace it back.
Which team delivered the broken part? And who gave them the wrong input?
The network does the same, starting from its answer.
The 3 should be brighter, so it gets a strong push up.
The 4 should be dark, so it gets a strong push down.
The 0 is almost right. It hardly needs to move.

### 7. The wishes travel backward
> The neuron for 3 and three levers, one at a time: its bias, the weights from the brightest neurons, the previous layer. The third lever becomes an orange arrow to the layer before, which does the same, back to the pixels: "the error propagates backward".
How do you make the neuron for 3 brighter? There are three ways.
Raise its bias.
Change its weights, above all those coming from bright neurons.
A dark neuron carries almost nothing, so its weight hardly matters.
Or change the neurons of the layer before.
But we can't set those directly. They come from the layer before them.
So the third way becomes a wish, sent backward.
That layer adds up the wishes it receives, changes its own numbers,
and sends its own wishes one layer further back.
Until we reach the pixels, which nobody can change.
The error travels backward. That's why it's called backpropagation.

### 8. Watch it learn
> Ten digits, ten arrows in different directions, one average arrow: "one step". Then the post's real training: the output for 4 fades, the one for 3 rises to 1.00, the wishes shrink. Counters: 30 passes, 180,000 steps, "94.9% of 10,000 new digits".
One image isn't enough. A single 3 would teach the network to see 3 everywhere.
So we take ten images, average their wishes, and take one small step.
Then ten more. And ten more.
This is a real training run, seen from inside.
At first, the 4 is the brightest.
Step after step, the wishes shrink, and the 3 takes its place.
After 180,000 steps, about ten seconds on a laptop, the network says 3, and it's almost certain.
Then we test it on ten thousand digits it has never seen.
It gets about 95 percent of them right.
Nobody told it what a 3 looks like. Only the numbers have changed.

### 9. Any book is a teacher
> A shelf; one book opens: Robinson Crusoe. "I was born in the year" and a card covering the next word; the card lifts: 1632. The window slides along the sentence: "in the" → city, "city of" → York, "of a" → good, "good" → family, each one dropping into a pile of examples: input, right answer. "Digits: people wrote the labels. Text: the book has them." Then the word "self-supervised".
But for those digits, someone had to write down every right answer.
So how do you train a language model, on billions of sentences?
Take any book. Say, Robinson Crusoe.
Show the network how a sentence begins, and cover the next word.
I was born in the year… what comes next?
The network guesses. Then you uncover the word: 1632.
The right answer was already in the book.
Now slide one word forward, and do it again.
In the city of… York.
Of a good… family.
One sentence gives you many exercises, and each comes with its solution.
It's supervised learning, but nobody has to write the answers. The text does.
That's why it's called self-supervised.

### 10. The same blame, billions of numbers
> The ten outputs 0–9 stretch into a very long row of words: "128,256 outputs (Llama 3.1)". The row's bars: other words high, "York" low; the target: York 1, all the others 0. The cost, then the orange wave backward through a tall stack of 32 layers: "8 billion numbers". The York bar grows a little. The loop: guess, compare with the book, send the blame back, small step.
And the rest works just like our digits.
Instead of ten outputs, there's one for every piece of text the model knows.
In Llama 3.1, that's more than 128 thousand.
At first, the word York gets almost nothing.
The book says it should have been York.
So the cost is high, and the blame travels backward,
through 32 layers, and 8 billion numbers.
Each one moves a tiny bit, and next time York is a little more likely.
Then comes the next word. And the next. Trillions of times.
To get good at this, the model has to pick up grammar, facts, and a lot about the world.

### 11. Recap and next episode
> Four steps in a loop, each with its drawing: guess, measure the cost, send the blame back, small step. The digit 3 on one side, the open book on the other: "the same idea". The end card: code4projects.org, How a Neural Network Learns; next episode: What a Large Language Model Is.
So, how does a neural network learn?
It makes a guess. The cost says how wrong it is.
Backpropagation shares the blame, and every number takes a small step.
With digits, people give the right answers. With text, the next word does.
In the next episode, we'll open the result: a large language model.
The full article is linked below. See you there.

## Short

### 1. A 3 that becomes a 4
> The handwritten 3 enters the network; "4" comes out, huge and red. Then "How does it learn?"
This is a 3. But this neural network says: it's a 4.
So how does it learn from its mistake?

### 2. A 3 is a grid of numbers
> The 3 with its grid, 28 × 28. The view goes into a corner: every pixel shows its number, 0 on white, 1 on black, the greys in between. The view goes back: the whole 3 is written in numbers. Then: 784 numbers in, the network, ten scores out as columns, 0 to 9; the 4 is the highest, 0.83.
To the network, this 3 is just a grid of 28 by 28 pixels.
And each pixel is a number: zero is white, one is black.
Step back, and the 3 is still there, written in numbers.
So 784 numbers go in, and ten come out: a score for each digit.
The highest score wins. Here, it's the 4, with 0.83.

### 3. Who is to blame?
> The network's connections light up, with random numbers on them: "13,002 numbers", then question marks.
On the way, 13,002 other numbers decide the result. At the start, they're random.
Which ones are to blame?

### 4. Measure the error
> Two bars only: the 4 at 0.83, target 0; the 3 at 0.13, target 1. The two gaps in red: "error".
First, measure the error.
The 4 got 0.83. It should be zero.
The 3 got 0.13. It should be one.

### 5. Backpropagation
> The orange wave runs from the output back to the pixels, layer by layer; the numbers on the connections change a little. "Backpropagation", large.
Then send that error backward, layer by layer.
Every number gets its share of the blame, and moves a tiny bit.
This is backpropagation.

### 6. Now it says 3
> The post's real training run: the bar of the 4 fades, the one of the 3 rises to 0.998; the counter reaches 180,000 steps.
Repeat it, with thousands of digits, again and again.
And now the network says 3.

### 7. The same algorithm in a Transformer
> "Transformer", a tall stack of layers. The page of Robinson Crusoe with the next word covered; then the bars of the next words, York almost at zero, its target at 1: "error". 
Now, the Transformers behind ChatGPT. They learn with the same algorithm.
Only the question changes. Take any book, and cover the next word.
In the city of… what comes next?
The model gives a probability to every piece of text it knows.
At first, the right word, York, gets almost nothing. That's the error.

### 8. The same wave, billions of numbers
> The same orange wave as in scene 5 goes back through the stack: "32 layers", "8 billion numbers (Llama 3.1 8B)", beside the small network's 13,002. Then York's bar grows; "trillions of times".
And just like before, the error travels backward.
Not through 13,002 numbers, but through billions of them.
In a model like Llama 3.1, 32 layers and about 8 billion numbers.
Each one moves a tiny bit, and York becomes a little more likely.
Then the next word, and the next. Trillions of times.

### 9. One algorithm
> The 3 on one side, the book on the other, one orange arrow back under both: "backpropagation". Then "1986" and "today". "Full video on the channel".
A handwritten 3, or the next word of a book: the recipe is the same.
Guess, measure the error, send it back.
Backpropagation became famous in 1986.
Today, it still trains almost every neural network, ChatGPT included.
The full video shows it step by step.

## Pronunciation
- 0.83: zero point eight three
- 0.13: zero point one three
- 0.10: zero point one
- 0.01: zero point zero one
- 0.87: zero point eight seven
- 0.76: zero point seven six
- 2.96: two point nine six
- 784: seven hundred and eighty-four
- 13,002: thirteen thousand and two
- 180,000: one hundred and eighty thousand
- 1986: nineteen eighty-six
- 1632: sixteen thirty-two
- Llama 3.1: lah-ma three point one
- backpropagation: back propagation

## Notes

Episode 3 of the series on YouTube, an optional deep dive (the author, 2026-12-28), between How Machines Learn and
What a Large Language Model Is.

The continuity with episode 2, already published: its end announces "a real language model". Scene 1 joins the two
("Before we open a language model…"), so episode 2 works without a new upload. Episode 4 begins with "In the last
episode, we saw how a network learns to predict the next word": scenes 9 and 10 make it true of this episode too.

Asked by the author (2026-12-28): show that a language model trains on any book, with the next word as the right
answer. This article has only a paragraph on it ("From 13,002 Numbers to Billions"); the table of Robinson Crusoe and
the term self-supervised come from How Machines Learn. Episode 2 shows the idea in half a minute; here it goes further:
the window that slides, the outputs, the cost and the blame for one word.

Facts, from the posts: MNIST, 1998, 70,000 digits, 28 × 28 pixels; 784, 16, 16, 10; 13,002 numbers; 4 at 0.83, 3 at 0.13,
cost 2.96; one backward pass for all the directions; batches of 10, 30 passes, 180,000 steps, about ten seconds on a
laptop; 3 at 0.998 at the end; 94.9% of 10,000 test digits ("about 95 percent"); Llama 3.1 8B: about 8 billion
numbers, 32 layers, 128,256 tokens; trillions of tokens.

What the script says differently from the posts:

- "Every piece of text the model knows" for tokens, which episode 4 explains. York is treated as a single word.
- The cost of a language model is not the sum of squares used for the digits, but it comes from the probability given to
  the right token; the script only says that it is high when that probability is low.
- For simplicity, one word at a time: in practice a model trains on many positions and many texts together.
- "Almost certain": 0.998, shown on screen.

Cut from the post: how many layers and neurons to use (the two tables), the same answer for six digits, the cost of the
whole network (2.40), the smaller valleys, Rumelhart, Hinton and Williams (1986) and the Nobel Prize (1986 is in episode
1), PyTorch and TensorFlow.

The Short (the author, 2026-12-28): it starts from the 3 taken for a 4, not from the text, and its point is that
backpropagation, which trains this small network, is the algorithm that trains today's Transformers too. "ChatGPT" stands
for the large language models; the bars of the next words are illustrative.

Scene 4 (the author, 2026-12-28): the gap and its square worked out for the 0 and the 3 before the total. The numbers on
screen are rounded, as in the post: the ten penalties shown add up to 2.97, the exact ones to 2.96; the screen says so.

Illustrative, not data: the failed project, the bars of the next words, York's bar and how much it grows, the thickness of
the blame in the language model.

Previous episode: How Machines Learn. Next: What a Large Language Model Is.
