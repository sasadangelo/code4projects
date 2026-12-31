---
video: dont-fear-intelligent-machines-work-with-them
posts: [dont-fear-intelligent-machines-work-with-them, what-ai-really-is]
language: en
status: approved
---

# Don't Fear Intelligent Machines: How an LLM Picks the Next Word

## Long

### 1. Who is bigger, a dog or a cat?
> A chat: "Who is bigger, a dog or a cat?", and the answer appears word by word. The chat window opens like a box: inside, only numbers. The label "Llama 3.1 8B", then the whole journey as a line of seven empty stops, which will light up one by one during the video.
Who is bigger, a dog or a cat?
Ask a chatbot, and the answer comes in a second.
But inside the model, nothing has ever seen a dog.
Nothing in there knows what a dog is.
So where does the answer come from?
Let's open the box, and follow this one question through a real model.
It's Llama 3.1, from Meta. Its files are public, so you can check the numbers.

### 2. The tokenizer: words become numbers
> Stop 1, "tokenizer". The question is cut into ten pieces, each in its box: Who, is, bigger, a comma, a, dog, or, a, cat, a question mark. Then an aside: "tokenization" cut into "token" + "ization". The vocabulary, a long numbered list: under each box its number drops in: 15546, 374, 11493, 11, 264, 5679, 477, 264, 8415, 30. The two "a" light up together: 264. The words fade and only the ten numbers stay.
A neural network can't read. It only works with numbers.
So the first piece of the model, the tokenizer, cuts the question into tokens.
Eight words, a comma, and a question mark: ten tokens in all.
Common words stay whole. Rarer ones are split, like token, and ization.
Each token has a number, in a fixed list called the vocabulary.
Dog is number 5679. Cat is 8415.
The word "a" appears twice, and gets the same number twice: 264.
Llama's vocabulary has 128,256 entries.
From here on, the words are gone. The model only sees these ten numbers.

### 3. The embedding matrix: a number becomes a vector
> Stop 2, "embedding matrix". A huge table: on the side "128,256 rows: one per token of the vocabulary", at the top "4,096 columns: the dimensions". The 5679 of "dog" slides down the rows and stops at its own; the row comes out: 0.012, −0.080, 0.033 … 0.051 ("example values"). "128,256 × 4,096 = 525 million numbers". Then ten rows come out, one per token: a small table, 10 × 4,096.
But 5679 is just a label. It says nothing about dogs.
So the model looks it up in a giant table: the embedding matrix.
It has one row for each token of the vocabulary: 128,256 rows.
And each row holds 4,096 numbers.
We go down to row 5679, and take it out. That's the dog.
A list of numbers like this is called a vector.
The whole table holds more than half a billion numbers, all learned during training.
Our ten tokens become ten vectors: a small table, ten rows by 4,096.

### 4. A vector is a point in space
> First a line with one number, then a sheet with two (x, y), then a space with three (x, y, z): a point in each. "4,096 dimensions?" with a question mark: impossible to draw. "So let's think in 3D": the space turns slowly, with dog and cat close together, bicycle far away. Then the clusters of the post: history, music, science; Queen near the monarchs, and near the bands.
What do those numbers mean? They are coordinates.
With two numbers, you find a point on a map. With three, a point in a room.
With 4,096 numbers, you find a point in a space with 4,096 dimensions.
Nobody can imagine that. So let's think in three dimensions. The idea is the same.
Every token is a point, and tokens with similar meanings are close together.
Dog is near cat, and far from bicycle.
And Queen? It could be the monarch, or the band.
On its own, the vector can't tell. It needs the words around it.

### 5. Adding the position
> Stop 3, "position". The two questions one above the other, the tokens numbered from 0 to 9: "a dog or a cat?" (dog 5, cat 8) and "a cat or a dog?" (cat 5, dog 8); dog and cat swap places, the numbers stay. Then the calculation, large, "simplified: 3 numbers": dog (0.8, 0.3, 0.5) + position 5 (0.1, 0.2, 0.0) = (0.9, 0.5, 0.5); below, the same dog + position 8 (0.0, −0.1, 0.3) = (0.8, 0.2, 0.8). The two results light up: different. In the 3D space, from the point "dog" two arrows go to two near points: "dog, position 5" and "dog, position 8"; the same for cat, with (0.7, 0.4, 0.6): (0.8, 0.6, 0.6) and (0.7, 0.3, 0.9).
One thing is still missing: the order.
Ask "a dog or a cat?", or "a cat or a dog?". The words are the same.
So the rows of the table are the same, too. The model couldn't tell the two questions apart.
That's why each position has a vector of its own, and it's added to the token's.
Counting from zero, in our question dog is in position five.
So we take the vector of dog, and add the one of position five.
Now swap them. Dog moves to position eight, and we add a different vector.
Same word, but the result has changed.
In our space, it's the same dog, in two slightly different points. And so is the cat.
Now each vector says two things: what the token is, and where it is.

### 6. The decoder: 32 layers
> Stop 4, "decoder". The table 10 × 4,096 enters a stack of 32 layers. One layer opens: 1, "attention": lines from each row to the rows before it, thick towards the ones that matter; 2, "feed-forward": each row goes through a small neural network, on its own. The table comes out with the same shape and enters the next layer: 1, 2, 3… 32. Then the post's driver, with bigger, dog and cat on the navigator. At the end only the last row stays lit: the question mark's, "the destination vector".
Now the ten vectors enter the heart of the model: the decoder.
It's a stack of 32 identical layers. Each one does two things.
First, attention: every token looks at the ones before it,
and takes information from those that matter.
That's where Queen moves toward the monarch, or toward the band.
Second, a small neural network adjusts each vector, on its own.
Ten vectors go in, ten come out. Then the next layer, for 32 times.
Imagine driving through that space with a navigator.
Bigger, dog, and cat are the landmarks. They tell you where to turn.
You reach the destination, without understanding the city.
At the end, the model keeps only the last vector, the one of the question mark.
It's the only one that has seen the whole question. That's our destination.

### 7. The unembedding matrix: a score for every token
> Stop 5, "unembedding matrix". The 3D space: the car stopped at an empty point; around it the tokens A, The, Dog. "Simplified: 3 numbers instead of 4,096". The destination: (2, 1, 1). The calculation, large, one step at a time: "A" (1, 1, 1): 2 × 1 + 1 × 1 + 1 × 1 = 4. Then "The" (1, 0.5, 0) = 2.5 and "Dog" (0.5, 0, 0.5) = 1.5. The three rows are part of the table: 128,256 rows by 4,096. The column of results: "128,256 logits".
We've arrived at a point in space. But there's no word exactly there.
So which token fits best? The model compares our point with all of them.
It uses a second giant table, the unembedding matrix. Again, one row for each token.
Let's do it by hand, with three numbers instead of 4,096.
Our destination is two, one, one. The token "A" is one, one, one.
Multiply them in pairs: two, one, and one. Add them up: four.
That's the score of "A". For "The", we get 2.5. For "Dog", 1.5.
The better a token fits, the higher its score.
These scores are called logits. The real model computes 128,256 of them.

### 8. Softmax: from scores to probabilities
> Stop 6, "softmax". Three rows: A 4, The 2.5, Dog 1.5. Column 1, "e to the score": 54.6, 12.2, 4.5. Under it the sum: 71.3. Column 2, "divided by the sum": 54.6 / 71.3 = 0.77, 12.2 / 71.3 = 0.17, 4.5 / 71.3 = 0.06. The bars grow: 77%, 17%, 6%; "total 100%". At the end the formula appears, small, with its two parts lit in the same colours as the columns. "Only 3 tokens, for simplicity".
A score of four, or 2.5. But how likely is each token?
That's the job of a formula called softmax. It has two steps.
First, it raises the number e, about 2.718, to each score.
Four becomes 54.6. 2.5 becomes 12.2. And 1.5 becomes 4.5.
See? Small gaps become big gaps.
Then it divides each one by the total, 71.3.
So "A" gets 77 percent. "The" gets 17. "Dog", six. Together, one hundred.
Now we have probabilities. And notice: nobody asked if they're true.
Only how likely each word is, right here.

### 9. The temperature
> A slider labelled "temperature", from 0 to 1, with a thin dashed piece that goes on to 2 ("some tools"). The scores 4, 2.5, 1.5 are divided by it before softmax. At 1: nothing changes, 77, 17, 6. At 0.5: the scores become 8, 5, 3; the bars 95, 5, less than 1. Near 0: the bar of "A" fills up, the others vanish: "almost always the same answer". Then the slider goes back up, and the other bars grow again. The two ends: "predictable" at 0, "creative" at 1.
You may have seen a setting called temperature. This is where it acts.
It usually goes from zero to one. Some tools go up to two.
Before softmax, every score is divided by the temperature.
At one, nothing changes. "A" keeps its 77 percent.
At 0.5, our scores double: eight, five, three. The gaps grow, and "A" jumps to 95.
Close to zero, "A" takes almost everything. The answer is nearly always the same.
So a low temperature makes the model predictable.
A high one leaves room for the other words, and the text gets more creative.

### 10. Choosing the token
> Stop 7, "sampling". First "greedy": the finger always on the tallest bar. Then "sampling": the bars in order; top-k: a line after the first 50, the rest goes dark; top-p: the bars add up from the top until 90%, the rest goes dark. Then a wheel with the tokens that are left, each with a slice as wide as its probability; it spins and stops on "A". In a second chat, it stops on "The".
Now the model has to pick one token.
The simplest way is to always take the most likely. It's called greedy.
It's predictable, but a bit boring. So most chatbots use sampling: they draw one at random.
Not from all of them, though. First, the unlikely ones are thrown away.
Top-k keeps a fixed number of tokens: the fifty most likely, for example.
Top-p keeps just enough to reach a total, say 90 percent.
Then comes the draw. The likelier the token, the more often it wins.
That's why the same question can get two different answers.
This time, it's "A".

### 11. And again, for every token
> "A" flies to the end of the question: 11 tokens. The seven stops light up in a fast loop, one word at each turn: A, dog, is, usually, bigger, … then the end marker. A counter: "100 words ≈ 130 trips". The question mark over a dog: "?".
All that work, for one token. And "A" is not even the answer.
So the model adds it to the question, and starts the whole trip again.
Now with eleven tokens. Then twelve. Then thirteen.
Until it picks a special token, that means: my turn is over.
An answer of one hundred words takes about 130 trips through the 32 layers.
Billions of multiplications each time. And none of them knows what a dog is.

### 12. Just a tool
> The seven stops, all lit: tokenizer, embedding, position, decoder, unembedding, softmax, sampling; at the end one word: "next token". Then a list, struck out one by one: sentient, intelligent, hurt us, take our jobs. "Applied algebra", with a small matrix multiplication. Then a tool, large, and under it "it depends on how we use it".
So that's what a Large Language Model is: a tool that predicts the next token.
There's no mind in there. It isn't sentient. It isn't even intelligent.
It's applied algebra: matrices, multiplied again and again.
It can't decide to kill us, or to steal our jobs. It doesn't decide anything.
People do. Some jobs will change, or disappear, but because of how we use it.
It's a tool. And like any tool, it all depends on who holds it.

### 13. Don't fear it, work with it
> A card of the first video, "What AI Really Is", with its lesson. Then the chessboard: 1997, Deep Blue and Kasparov, 3½–2½; a player beside a computer, "better players". The quote, large: "Don't fear intelligent machines — work with them.", Garry Kasparov, TED talk. The end card, as before.
In the first video of this series, we learned an important lesson:
the people who gain the most from AI will be the ones who can work with it.
Chess players have known it for decades.
In 1997, a computer beat the world champion, Garry Kasparov.
Players didn't disappear. They trained with the machines, and got better.
And years later, in a TED talk, Kasparov himself said:
Don't fear intelligent machines. Work with them.
In the next episode, we'll go inside those layers, and see how words look at each other.
The full article is linked below. See you there.

## Short

### 1. Does ChatGPT know what a dog is?
> A dog's silhouette with a question mark. The chat: "Who is bigger, a dog or a cat?" and the answer "A dog…". Then "No." large.
Does ChatGPT know what a dog is?
No. And yet it can tell you that a dog is bigger than a cat.
Here's how.

### 2. For the model, a dog is a number
> The question cut into ten pieces; under each its number; "dog" lights up: 5679. The words fade, the numbers stay. "Llama 3.1".
First, your question is cut into pieces, and each piece becomes a number.
In a model like Llama 3.1, dog is 5679. Cat is 8415.
From now on, the words are gone.

### 3. A point in space
> 5679 is a row of a huge table: 128,256 rows, one per token. The row comes out and turns into a point in a 3D space that turns slowly: dog close to cat, bicycle far away. "4,096 dimensions, here 3".
Each number is a row in a giant table, with 4,096 numbers inside.
They are the coordinates of a point, in a space with 4,096 dimensions.
Imagine it in 3D: similar words are close together.

### 4. The trip
> The points of the question light up in the 3D space; a line goes through bigger, dog and cat and stops at an empty point: "here". "32 layers".
Then the words look at each other, through 32 layers.
Bigger, dog, cat: they work like landmarks, and lead to a new point in that space.

### 5. Which word is closest?
> Around the point, three words with their bars: A 77%, The 17%, Dog 6%. "128,256 candidates". A wheel spins and stops on "A".
Which word fits best at that point? The model gives a percentage to each one.
"A", 77 percent. "The", 17. "Dog", six.
Then it draws one, a bit like rolling dice.

### 6. One word at a time
> "A" joins the question; the loop turns: A, dog, is, bigger… Counter of the trips.
It picks "A", adds it to the text, and starts all over again.
For every single word, until the answer is complete.

### 7. Just a tool
> "predicts the next token". Then struck out one by one: sentient, intelligent, kill us, steal our jobs. "Applied algebra". Then "a tool", large: "it depends on how we use it".
So, in the end, an LLM is just a tool that predicts the next token.
It isn't sentient. It isn't intelligent. It's applied algebra.
It can't decide to kill us, or to steal our jobs.
It's a tool. It all depends on how we use it.

### 8. Work with it
> The lesson of the first video. A chessboard, a player beside a computer: "for decades". The quote, "Garry Kasparov, TED talk". "Full video on the channel".
We said it in an earlier video: the winners will be the people who can work with AI.
Chess players have done it for decades.
As Garry Kasparov said in a TED talk: don't fear intelligent machines. Work with them.
The full video follows the numbers, step by step.

## Pronunciation
- 15546: fifteen thousand five hundred forty-six
- 5679: fifty-six seventy-nine
- 8415: eighty-four fifteen
- 128,256: one hundred twenty-eight thousand, two hundred fifty-six
- 4,096: four thousand ninety-six
- 1997: nineteen ninety-seven
- Llama 3.1: lah-ma three point one
- Llama's: lah-ma's
- 2.5: two point five
- 1.5: one point five
- 0.5: zero point five
- Kasparov: Kasparoff
- TED: Ted
- LLM: L L M
- Top-k: top K
- Top-p: top P
- softmax: soft max
- Softmax: soft max
- 54.6: fifty-four point six
- 12.2: twelve point two
- 4.5: four point five
- 71.3: seventy-one point three
- 2.718: two point seven one eight
- unembedding: un-embedding
- ization: eye-zay-shun

## Notes

Episode 6 of the series on YouTube (every part is an episode, numbered like the part). Episode 5, Choosing and Using an AI
Model, has its own video, made after this script and published before it: episode 4 announces it as the next one. This script does not mention a previous episode, so it
can go out before or after it. Next: Inside the Decoder: How Attention Works (part 7, an optional deep dive).

From the author's remarks (episode 3, and on 2026-12-30 on this script): every step of the model is shown, in order and with its
name, but simplified; every number is shown where it comes from; the calculations are done by hand on one example. The
vectors are points in a space with N dimensions, drawn in 3D because more cannot be imagined; so the example of the score
uses three numbers instead of 4,096.

Facts, from the post: the ten tokens and their Llama 3.1 numbers; 128,256 tokens; 4,096 numbers each; 525 million numbers in the
table ("half a billion"); 32 layers; top-k 40–50 and top-p 0.9 as typical values; about 130 passes for a hundred words;
Kasparov's sentence. From What AI Really Is: Deep Blue beat Kasparov in 1997, and chess players train with engines.

Illustrative, not data (the screen says "simplified" or "example"):

- the three-number vectors and the scores 4, 2.5, 1.5, which are exact products of those vectors;
- the percentages: the exact softmax of the three scores alone (77, 17, 6; at temperature 0.5: 94.6, 4.7,
  0.6, shown as 95, 5 and less than 1). In the real model all 128,256 tokens share the 100%;
- the row of "dog" (the post's illustrative values), the places of the words in the 3D space, the words of the answer.

What the script says differently from the post:

- The embedding matrix has one row per token (128,256 × 4,096), as in the model's file and in the post's figure of the full
  journey; the post's section on the matrix draws it the other way, one column per token. It is the same table, turned.
- The position: the script adds a vector to the token's, as the original Transformer does and as the post explains first. Llama
  gets the same effect inside attention, by rotating the vectors (RoPE, in the post). The vectors of dog, cat and the
  positions are examples with three numbers; the sums are exact.
- The second question, "a cat or a dog?", is not in the post: it shows why the position matters. Positions 5 and 8 are exact.
- The temperature "usually goes from zero to one, some tools go up to two" is not in the post: it is the range that the APIs
  accept (Anthropic 0 to 1, OpenAI 0 to 2). The formula accepts any value above zero, and the post explains T above 1.
- "Every token looks at the ones before it": in fact also at itself.
- The ending (the author's request, 2026-12-31): no sentience, no intelligence, no will to kill us or steal jobs; a tool, applied
  algebra. The post says the same, and also that some jobs will disappear: the long video keeps it, as an effect of how
  people use the tool.
- "In the first video of this series" is episode 1, What AI Really Is: "the winners are the people who learn to work with it".

Cut from the post: the name Byte Pair Encoding, the space inside the tokens (Ġ), GPT-4o's numbers, the special tokens other than
the end one, the tokenizer.json file, the matrices with shared weights, cosine similarity, the names RoPE and feed-forward in the
voice (feed-forward is on screen), the context window (episode 4 has it).

End card: made for YouTube's end screen, with an empty place for the next video on the left and for the Subscribe button on the
right, so that they cover nothing.
