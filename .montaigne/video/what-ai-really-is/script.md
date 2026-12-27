---
video: what-ai-really-is
posts: [what-ai-really-is, how-machines-learn]
language: en
status: approved
---

# What AI Really Is: 70 Years from Alan Turing to ChatGPT

## Long

### 1. When was AI born?
> "When was AI born?" A year counter over a timeline: it hesitates between 2010 and 2022 ("most guesses"), then rolls back to 1950, past "Moon landing, 1969".
When was artificial intelligence born?
When I ask an audience, most people guess somewhere between 2010 and 2022.
The real answer is the 1950s.
AI is older than the Moon landing.
So why does it feel like it arrived overnight?

### 2. Seventy years in a few minutes
> An empty timeline draws itself with the curve of enthusiasm; then a small circle inside a big one: "what we talk about" in "the whole field of AI".
In the next few minutes, we'll follow seventy years of AI:
the big ideas, the failures, and the one paper that changed everything.
Then we'll see why the AI everyone talks about today is only a small part of the story.

### 3. Can machines think?
> 1950, Alan Turing, the question typed out. Then figure 1 of the post redrawn: the judge, a wall, two hidden players; messages cross the wall. "The Turing test": from "What is a machine?" to "What can it do?".
Let's start in 1950.
The British mathematician Alan Turing asks a simple question: can machines think?
He quickly decides the question is too vague.
What does "think" even mean? So he replaces it with a game.
A judge exchanges written messages with two hidden players.
One is a human. One is a machine.
If the judge can't tell which is which, the machine passes.
Today we call it the Turing test.
Notice what he did: he stopped asking what a machine is,
and started asking what it can do.

### 4. The name: Dartmouth, 1956
> "Summer 1956, Dartmouth College": a row of researchers; "Artificial Intelligence" typed letter by letter; McCarthy's definition; "Many possible methods" around "The goal".
Six years later, in the summer of 1956,
a small group of researchers meets at Dartmouth College.
Their project gives the field its name: artificial intelligence.
One of them, John McCarthy, describes it as the science and engineering of making intelligent machines.
That's a goal, not a method.
Nothing in it says a machine has to work like a brain.
Keep that in mind, because it explains a lot of what comes next.

### 5. Hopes and AI winters
> The curve of enthusiasm rises and falls twice, with snow in the winters. 1958, the perceptron; the staircase light with two switches (XOR) and a straight line that cannot split the colours; the expert systems' wall of rules; 1986, backpropagation through a small network.
What comes next is a roller coaster.
In 1958, a machine called the perceptron learns to recognize simple shapes.
The newspapers promise machines that will walk, talk, and see.
Then researchers show that a single layer of these artificial neurons
can't learn a very simple rule.
Think of a staircase light with two switches:
flip either one, and the light changes.
One layer can't learn that.
Money disappears. The first AI winter begins.
In the 1980s, AI comes back with expert systems: thousands of rules, written by hand.
They work, until someone has to maintain them.
And a second winter follows.

### 6. From one neuron to a network
> The staircase light's chart again: no line splits the four points. A second neuron; one line for "at least one switch is up" (OR), one for "both are up" (AND); a third neuron combines them and the light comes on. Layers stacked into a network. An error at the output and a question mark on the weights; 1986, backpropagation sends the error back. Then a shallow 1980s network, two gauges nearly empty (data, computing power), an arrow to the 2010s.
But the ideas don't die.
The way out was simple: use more than one neuron.
One neuron learns: at least one switch is up.
Another learns: both switches are up.
A third combines them: the light is on when the first says yes, and the second says no.
Two lines instead of one, and the staircase light is solved.
Stack neurons in layers, and a network can learn far more complex rules.
But there's a catch: when a network with layers makes a mistake, which weight is to blame?
In 1986, a paper on backpropagation answers that question.
It sends the error back, from the last layer to the first, and tells every weight which way to move.
It's the method we still use to train neural networks.
Still, the networks of the 1980s had only a few layers.
Deeper ones needed far more data, and far more computing power, than anyone had.
They had to wait until the 2010s.

### 7. The comeback: chess, images, Go
> 1997: Deep Blue beats Garry Kasparov, a chess board and a tree of moves, "200,000,000 positions per second", guided by rules written with grandmasters. 2012: AlexNet, a grid of labeled images, the error bars (about 40% lower). 2016: a Go board. A person and an engine playing together.
In 1997, IBM's Deep Blue beats the world chess champion, Garry Kasparov.
It examines around two hundred million positions per second.
But not blindly: thousands of chess rules, tuned with grandmasters, tell it which positions are good.
What it never does is learn chess on its own, the way modern AI does.
Then, in 2012, everything speeds up.
A neural network called AlexNet wins a major image recognition contest,
with an error rate about forty percent lower than the runner-up.
Two ingredients make it possible: lots of labeled images, and graphics cards.
Four years later, AlphaGo beats Lee Sedol at Go,
a game many people believed was too intuitive for a computer.
So did machines end chess? No.
Today an engine on a laptop beats any world champion,
yet chess is more popular than ever.
The best players train with the engines.
There's a lesson here.
When a machine gets better than us at something,
the winners are the people who learn to work with it.

### 8. 2017: the Transformer
> "AI in 2016": recognize faces ✓, win at Go ✓, hold a conversation ✗. A sentence seen through a keyhole, one word at a time, the first words fading. The paper's title page, June 2017, eight authors; "The Transformer". The door opens and every word links to the others; "Faster training": one by one vs all at once.
Still, in 2016, AI had a problem.
It could recognize faces and win at Go, but it couldn't hold a decent conversation.
Language models of the time read one word at a time,
like someone reading a page through a keyhole.
By the end of a long sentence, they had often forgotten the beginning.
In June 2017, eight researchers, most of them at Google,
publish a paper called Attention Is All You Need.
It introduces the Transformer.
The idea: let the network look at all the words at once,
and work out which ones matter to each other.
That does more than improve understanding.
It makes training much faster, so models can learn from enormous amounts of text.
We've opened the door, and thrown away the keyhole.

### 9. From GPT to ChatGPT
> The pace: GPT 2018, GPT-2 and GPT-3 as circles whose area is the number of parameters. November 30, 2022: ChatGPT, a curve to a hundred million users in two months. 2023: Llama on a laptop. 2025: DeepSeek R1, Nvidia's fall. The names change over "Transformer, 2017". "72 years" between "AI is born" and "most of us meet it".
Now watch the pace.
2018: the first GPT.
2019: GPT-2, with one and a half billion parameters.
2020: GPT-3, with a hundred and seventy-five billion.
On November 30th, 2022, ChatGPT arrives.
Two months later, it has an estimated hundred million users.
In 2023, open models like Llama start running on ordinary laptops.
And in 2025, DeepSeek releases R1,
and Nvidia loses almost six hundred billion dollars of market value in a single day.
The names keep changing.
The foundation is still that 2017 architecture, made larger and trained on more data.
AI wasn't born with ChatGPT.
That was simply the moment most of us met it.

### 10. What AI really includes
> "Vehicle" = electric scooters? A scooter among cars, trains and planes. Then the four nested circles of figure 3, one per line, each with its definition and its example.
So what do we actually mean when we say AI?
Using the word only for ChatGPT is like saying vehicle,
and meaning only electric scooters.
You see them everywhere, but they're a small part of transport.
Picture four circles, one inside the other.
The biggest is artificial intelligence: any technique that lets a machine
do something we associate with human intelligence.
Your navigation app is in here.
It searches for a route, and it doesn't need to learn to do that.
Inside it is machine learning: systems that learn from examples instead of hand-written rules.
That's your spam filter.
Inside that, deep learning: neural networks with many layers.
That's the face recognition on your phone.
And in the smallest circle, generative AI:
systems that create new text, images, audio, or code. That's ChatGPT.
Every generative system is AI.
But most AI isn't generative.
It's working quietly, right now, and you probably don't notice it.

### 11. Narrow, general and super AI
> A ladder: Narrow AI (exists today), General AI and Super AI dashed ("does not exist"). ChatGPT on the narrow step, "unusually broad": an email, a contract, code; its limits. A headline "AI is about to become general": how it works, or how much it can do?
There's one more trap.
You'll hear people talk about general AI,
a machine that could handle any intellectual task a human can.
And super AI, better than us at everything.
Neither exists today.
So where does ChatGPT sit?
It's unusually broad:
the same model can write an email, summarize a contract, and explain code.
But it still makes serious mistakes,
and it doesn't understand the world the way we do.
So when a headline says AI is about to become general, ask what it really means.
Is it talking about how the system works, or how much it can do?
Don't treat AI as a toy.
And don't trust it like a person.

### 12. Recap and next episode
> Four cards ticked in turn: ~70 years old, 2 winters, 2017 Transformer, the smallest circle. Then house prices as points: "How does a machine learn from examples?" The end card: code4projects.org, "Next: How Machines Learn".
Let's put it together. AI is about seventy years old.
It survived two long winters.
In 2017, the Transformer opened the way to today's language models.
And generative AI is the smallest circle, not the whole field.
But we skipped a big question.
How does a machine learn from examples at all?
That's the next episode, and it starts with something surprisingly simple: a straight line.
The full article is linked below. See you there.

## Short

### 1. How old is AI?
> A year counter fills the screen at 2016, hesitates among the usual guesses, then rolls back to 1950: "half a century earlier".
How old is AI?
Most people guess it was born after 2010.
They're off by more than half a century.

### 2. The question
> 1950: "Can machines think?" beside a friendly machine; then 1956, Dartmouth, and the name "artificial intelligence".
In 1950, Alan Turing asked: can machines think?
In 1956, the field got its name: artificial intelligence.

### 3. One neuron
> 1958: one neuron with three inputs; two groups of dots split by a straight line; then the four dots of "one or the other" that no line splits; snow: the first winter.
In 1958, the first artificial neuron learned from examples instead of rules.
But one neuron can only draw a straight line.
It can't even learn one or the other, but not both.
The promises failed, and the first AI winter began.

### 4. A network of neurons
> Neurons in layers, joined left to right; 1986: an error at the output travels back to the first layer; two gauges, data and computing power, nearly empty; snow again.
The fix: neurons in layers, each one feeding the next.
In 1986, backpropagation showed how to train them, sending the error back through the layers.
But computers were too slow and data too scarce for big networks.
And AI went through a second winter.

### 5. Deep Blue
> 1997: a chessboard, a counter running to 200,000,000 positions per second, "search + grandmasters' rules", a cross on "learning".
In 1997, Deep Blue beat the world chess champion.
Not by learning, but by searching two hundred million positions a second, guided by grandmasters' rules.

### 6. The networks wake up
> 2012: six pictures recognised, with "millions of images" and "graphics cards"; 2016: a Go board filling up, AlphaGo.
In 2012, millions of images and graphics cards finally woke the networks up.
And in 2016, AlphaGo beat the champion of Go, a game thought too intuitive for computers.

### 7. The turning point
> 2017: the paper's title page, "The Transformer"; a sentence where "it" looks back at "cat"; an arrow down to 2022, ChatGPT.
In 2017, a research paper introduced the Transformer.
It reads all the words at once and learns which ones matter to each other.
Five years later, it reached your screen as ChatGPT.

### 8. Overnight?
> "overnight" struck through; the last frame: "70 years to go viral".
So AI didn't appear overnight.
It took seventy years to look like a sudden success.

## Pronunciation
- 1950: nineteen fifty
- 1956: nineteen fifty-six
- 1958: nineteen fifty-eight
- 1986: nineteen eighty-six
- 1997: nineteen ninety-seven
- 1950s: nineteen fifties
- 2010s: twenty tens
- 1980s: nineteen eighties
- 2010: twenty ten
- 2012: twenty twelve
- 2016: twenty sixteen
- 2017: twenty seventeen
- 2018: twenty eighteen
- 2019: twenty nineteen
- 2020: twenty twenty
- 2022: twenty twenty-two
- 2023: twenty twenty-three
- 2025: twenty twenty-five
- GPT-2: G P T two
- GPT-3: G P T three
- R1: R one
- Kasparov: Kasparoff

## Notes

The short began as "Short 1" of the same Claude Docs script (AI is older than you think). On the
author's request it now tells the whole story in eight scenes, each step born of the limit of the one
before (one neuron, layers and backpropagation, Deep Blue, the networks' return, the Transformer),
under 140 seconds so that it fits a free X account; vertical, with the captions burned in.

The script approved on Claude Docs ("What AI Really Is: copione e storyboard", 2026-12-25), made
again with the video skill: same words, same scenes, the captions in an `.srt` instead of burned
into the picture. Long sentences are split into two lines (each line is one caption).

Where the script differs from the post (approved then):

- Deep Blue: not blind brute force. Its evaluation used about 8,000 chess features designed by the team
  and tuned largely by hand with grandmasters' advice (Campbell, Hoane, Hsu, "Deep Blue", Artificial
  Intelligence 134, 2002); it did not learn on its own, as the post says.
- Backpropagation: the 1986 paper "answers that question" (how to train layers); the idea of the
  method was older.
- Scene 6 (added after the first render, on the author's request) follows How Machines Learn: OR, AND
  and a third neuron for XOR; the error sent from the last layer to the first; the 1980s networks
  had only a few layers, and deep ones came in the 2010s with large data sets and GPUs.
- The Transformer's authors: "most of them at Google" rather than eight Google researchers.
- Nvidia: "almost six hundred billion dollars" for the post's $593 billion.
- Added, not in the post: the Moon landing comparison.
- Cut: chatbots' memory between conversations.

Illustrative, not data: the curve of enthusiasm, the chess and Go positions, the tree of moves,
the expert system rules, the two gauges of scene 6, the training bars, the shape of ChatGPT's user curve, the house prices
of the last scene. The error bars keep the post's ratio (AlexNet 40% lower), not real values;
the GPT circles keep the ratio of the parameters (1.5 and 175 billion).
