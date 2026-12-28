---
video: how-machines-learn
posts: [how-machines-learn]
language: en
status: approved
---

# How Machines Learn: From a Straight Line to a Neural Network

## Long

### 1. What does "learning" mean?
> Three dials at 0.00 beside a tall red error bar; the dials turn a little at a time and the bar shrinks. Then a straight line morphs into a network, and a speech bubble: ChatGPT.
Everyone says that machines learn.
Almost nobody explains what that means.
The answer is less mysterious than it sounds.
The machine adjusts some numbers, a little at a time,
until its answers stop being so wrong.
We'll start with a straight line, and end with the idea behind ChatGPT.

### 2. Rules or examples?
> "Programming: a person writes the rules": a person and an if-then rule about the word "winner" and an unknown sender. Then "Machine learning: examples first": a grid of envelopes marked spam (red) or not spam (green), and the rules come out of them. A manual about dogs against a crowd of dogs.
In traditional programming, a person writes the rules.
If the subject contains the word winner,
and the sender is unknown, it's spam.
Machine learning turns this around.
You show the computer thousands of emails,
already marked as spam or not spam,
and it finds the rules by itself.
It's the difference between giving a child a manual about dogs,
and showing them a hundred dogs.

### 3. A line that learns
> The post's chart: price in thousands of euros against km from the center, six apartments. The first line goes up (slope 10, start 300), red error lines to each point, an error bar at 320. The line turns down step by step while the bar shrinks; a hiker walks downhill in fog. The final line (slope -34.4, start 882) and a house at 8 km: €607,000. Then "2 numbers" beside "billions".
Let's try it with house prices. Here are six apartments.
The farther they are from the city center, the less they cost.
We want a line that follows these points.
A line needs only two numbers: how steep it is, and where it starts.
The machine doesn't know them, so it guesses.
Its first line goes up, which is completely wrong.
On average, it misses the price by 320 thousand euros.
That's the error.
Now it asks a simple question.
If I change each number a little, does the error go up, or down?
It takes a small step in the right direction.
Then it does it again, and again.
It's like walking downhill in the fog.
You can't see the valley, but you can feel the slope under your feet.
This is called gradient descent.
After about a thousand steps, the line settles.
And now it can price an apartment it has never seen.
Eight kilometers from the center?
About 607 thousand euros.
That's training: adjusting numbers until the error is as small as possible.
Our line has two numbers.
A large language model has billions.

### 4. Dog or muffin?
> "Which one is it?": a muffin and a chihuahua face side by side. A chart of height against width: muffins in a cluster near the corner, dogs far away, one line between them. A chihuahua puppy, 9 cm, lands on the muffin side. Then "edges, texture, a nose" and a long list of rules crossed out.
But not every answer is a number.
Sometimes we need a category.
Is this a dog, or a muffin?
Let's measure only height and width. Muffins are small.
Most dogs are much bigger. So one line separates them.
Then a chihuahua puppy arrives, nine centimeters tall.
For our line, it's a muffin.
Two measurements aren't enough.
We need edges, texture, a nose.
And nobody can write all those rules by hand.
We need a model that finds its own clues: a neural network.

### 5. From one neuron to a network
> "One artificial neuron": inputs 0.8 and 0.3, weights × 1.2 and × 0.4, the sum and the bias, the neuron lights up. Three cards: weight 1.15, weight 0.38, bias -0.13, "parameters". Green points ringed by orange ones: one line fails, three lines make a triangle, many lines almost a circle. A dog photo enters a network; the layers light up with "edges", "shapes", "eyes, noses"; the output says dog 0.93, muffin 0.07; "learned, not programmed".
It's made of artificial neurons,
and each one does something very modest.
It multiplies each input by a weight, which says how important it is.
It adds everything up, plus a number called the bias.
Then it decides how strongly to fire.
Weights and biases are just like the two numbers of our line.
They start random, and training adjusts them.
Together, they're called parameters.
Seven billion parameters means seven billion of these numbers.
One neuron can only draw one straight line.
So imagine green points, surrounded by orange ones.
One line fails.
Three neurons draw three lines, and make a triangle.
With many neurons, the shape becomes almost a circle.
So we stack neurons in layers.
In an image network, the first layers typically find edges.
The next ones find shapes.
Deeper ones find eyes and noses.
Nobody programs this. It emerges from training.

### 6. Text is numbers too
> A dog photo turns into a grid of pixels, then a column of numbers: "only numbers". "I was born in the year" becomes 12, 57, 803, 9, 4, 911 through a dictionary; the network gives a score to each word, and 1632 wins. "The answer is already in the text": Robinson Crusoe's first line, with the next word hidden and revealed (1632, York). A shelf of books: "every book is a training set", and the loop guess, measure the error, adjust: "just like our line".
There's one catch.
A neural network only understands numbers.
It doesn't see a photo.
It sees a long list of brightness values.
And it doesn't read words either.
So we give every word a number, like in a dictionary.
The network does its calculations,
and gives every possible next word a score.
The best one is turned back into text.
And text has a wonderful property: the right answer is already there.
Take the opening of Robinson Crusoe.
I was born in the year… what comes next? 1632.
In the city of… York.
Nobody has to label anything.
Every book becomes a training set.
The network guesses the next word,
measures the error, and adjusts its weights.
Just like our line.

### 7. Attention
> Words pass through a keyhole one at a time, the first ones fading. "The animal didn't cross the street because it was too tired": an arc from "it" to "animal". "tired" becomes "wide" and the arc jumps to "street". "2017: the Transformer", attention: arcs from every word to every word at once. Then the stack: attention + next-word training + billions of parameters = "Large language model".
For years, though, networks read text one word at a time,
and their memory faded along the way.
By the end of a long sentence, the beginning was mostly gone.
Now read this one.
The animal didn't cross the street because it was too tired.
What does it refer to? The animal, of course.
But change one word. Because it was too wide.
Now it means the street.
In 2017, the Transformer used a mechanism called attention to solve this.
It looks at all the words at once, and works out which ones matter most.
And because it reads them in parallel, training became much faster.
Now put the pieces together.
Take attention, train it to predict the next word,
and scale it up to billions of parameters.
What you get is a large language model.

### 8. Recap and next episode
> The loop guess → measure the error → small step, with the error bar shrinking. The line with "2 numbers" beside a network with "billions": "the same idea". The end card: code4projects.org, How Machines Learn; next episode: How a Neural Network Learns.
So, how does a machine learn?
It makes a guess, measures the error, and takes a small step.
Again, and again.
First with two numbers. Then with billions.
It's the same idea.
In the next episode, we'll go inside a neural network, and watch it learn.
The full article is linked below. See you there.

## Short

### 1. How does a machine learn?
> "The machine learns." in quotes, then a question mark; the loop guess, measure the error, small step around a glowing dot, the error bar shrinking.
"The machine learns." Everyone says it.
Almost nobody explains it.
It makes a guess, measures the error, and takes a small step.

### 2. A line that learns
> Six apartments on the price chart, stacked for the vertical frame; the first line goes up, "misses by €320,000 on average"; the line turns down step by step, the error bar shrinks; a house at 8 km: €607,000.
Here are six apartments. Farther from the center, cheaper.
The machine's first line is completely wrong.
On average, it misses by 320 thousand euros.
So it moves the line a little, to make the error smaller.
Then again. And again.
Now it can price an apartment it has never seen.

### 3. From a line to a network
> One neuron draws one line through green points ringed by orange: a cross. Three neurons, a triangle; many, almost a circle. A dog photo through a network, layers labelled edges, shapes, eyes and noses: "learned, not programmed".
Now swap the line for artificial neurons.
One neuron draws one line.
Many neurons can draw almost any shape.
Stack them in layers, and they find eyes and noses on their own.
Nobody programs that.

### 4. Words are numbers too
> "I was born in the year" becomes numbers; "The answer is already in the text": the hidden next word turns into 1632.
For a network, even words become numbers.
And in a book, the right answer is always the next word.
I was born in the year… 1632.

### 5. Attention
> "2017: the Transformer", arcs of attention between words; the stack attention + next-word training + billions of parameters = Large language model; then the line beside the network: "Guess. Measure. Adjust."
Then, in 2017, came attention.
It looks at all the words at once, and works out which ones matter.
Put it together, with billions of parameters, and you get a large language model.
But the idea is the same. Guess. Measure. Adjust.

## Pronunciation
- 1632: sixteen thirty-two
- 2017: twenty seventeen
- 320: three hundred and twenty
- 607: six hundred and seven
- chihuahua: chee-wah-wah

## Notes

A new version, made with the video skill, of the two videos made before it (in ~/Downloads,
2026-12-27): the long one (5:31, 8 chapters) keeps their chapters, their examples and almost all
their words; the short is now vertical (9:16) with the captions burned in, written on its own.

What changed from the old videos:

- "After a few thousand steps" is now "after about a thousand steps", as the post says (the table
  of gradient descent ends at a = -34.4, b = 882 after about a thousand steps).
- The long video's lines are split where they ran over ~15 words (each line is one caption).
- The short: 5 scenes, about 175 words, about 1:10 — over the usual 30-60 seconds, like the old
  short (1:11) and the What AI Really Is short, so that it tells the whole path from the line to a
  large language model. Under 140 seconds, it fits a free X account.

Facts, all from the post: six apartments; the first guess a = 10, b = 300, error 320 thousand
euros; the final line a = -34.4, b = 882; 607 thousand euros at 8 km; muffins 5-8 cm, a chihuahua
puppy about 9 cm; "7 billion parameters"; Robinson Crusoe's first line (1632, York); the animal and
the street, from Google's 2017 announcement of the Transformer.

Cut from the post (as in the old videos): the TensorFlow Playground, the matrix multiplication,
Karen Zack's photo grid (a drawn chihuahua and a muffin instead), supervised and self-supervised
learning by name, the keyhole of recurrent networks by name.

Illustrative, not data: the intermediate steps of the line and their error values, the hiker in the
fog, the inputs and weights of the neuron (0.8, 0.3, × 1.2, × 0.4) and the parameter cards (1.15,
0.38, -0.13), the point clouds, the layers' pictures, the word indexes (12, 57, 803, 9, 4, 911,
from the post's figure) and the scores of the next words, the book shelf.

Next episode: How a Neural Network Learns (`how-a-neural-network-learns`; changed on 2026-12-28, when part 3 became an episode). Previous: What AI
Really Is.
