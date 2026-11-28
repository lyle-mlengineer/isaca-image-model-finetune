---
title: Faces of Kenya
subtitle: Fine-tuning an image model to generate realistic Kenyan faces
standfirst: A complete, beginner-friendly guide — from what a neural network is to a deployed model with a public URL.
author: Lyle Okoth
date: 2026
edition: First edition
---

# Part I — The ground floor

Everything in this book sits on four ideas: a parameter, a loss, a gradient, and a
dataset. If you understand those four, the rest is engineering.

## 1 · What we mean by "AI"

The words get used interchangeably and they should not be. Think of three nested circles.

**Artificial intelligence** is the outermost and vaguest: any system that does something
we would call intelligent if a person did it. A rule-based spam filter is AI. A chess
engine is AI. Neither learns anything.

**Machine learning** is the inner circle: systems that improve at a task by looking at
examples instead of following instructions written by a human. You do not tell a spam
filter what spam is; you show it ten thousand emails and let it find the pattern.

**Deep learning** is the innermost circle: machine learning done with neural networks
that have many layers. The "deep" refers to depth of composition — layer one sees edges,
layer five sees textures, layer twenty sees faces.

**Generative AI** is not a fourth circle; it is a job description. Most machine learning
predicts a label ("is this a cat?"). Generative models predict *the data itself* ("what
does a cat look like?"). A generative model has to understand the thing well enough to
produce a new one.

### What a neural network actually is

Strip away the vocabulary and a neural network is a very large function with knobs.

Take an image, 512 pixels wide and 512 tall, three colour channels. That is 786,432
numbers. Multiply them by a matrix of weights, add a bias, pass the result through a
simple non-linear function, and repeat — a few dozen times. Out comes another set of
numbers. For an image model, those numbers might describe noise; for a language model,
they might describe the next word.

The weights are the **parameters**. Stable Diffusion 1.5 has about 1.07 billion of them:
roughly 860 million in the image denoiser, 123 million in the text encoder, and 84 million
in the autoencoder that compresses images. Every one of those numbers started as random
noise and was nudged, billions of times, toward values that make the network's output
slightly less wrong.

That is the whole trick. There is no understanding in the philosophical sense, no symbols,
no database of facts. There is a function with a billion knobs, tuned by repetition.

### The loss, and the gradient

To tune a knob you need to know which direction to turn it. That direction comes from a
**loss function** — a single number that says how wrong the current output is.

For a face generator the loss is embarrassingly simple: *you added noise to this image;
how close was your guess at the noise?* One number, computed by subtracting two arrays
and squaring the difference.

The **gradient** is the derivative of that loss with respect to every parameter. It says,
for each of the billion knobs, "nudge me up and the loss gets slightly worse" or "nudge me
down and it gets slightly better". Computing it efficiently is what the backpropagation
algorithm does, and what GPUs exist to accelerate.

**Gradient descent** is then mechanical: take a small step in the direction that lowers
the loss. Repeat. The step size is the learning rate, and it is the single most
consequential number in any training run.

> **The one-sentence version.** A neural network is a differentiable function; training is
> hill-climbing on the error surface; a GPU is a machine for doing the arithmetic in
> parallel.

## 2 · How a model learns

Training a model is a loop, and the loop has exactly five beats. Every framework — PyTorch,
TensorFlow, JAX — is a different syntax for the same five beats.

1. **Sample a batch.** Take a handful of examples from the dataset. For us, four images.
2. **Forward pass.** Push them through the network and get predictions.
3. **Compute the loss.** Compare predictions to the truth and collapse the difference into
   one number.
4. **Backward pass.** Compute the gradient of that number with respect to every parameter.
5. **Update.** Move each parameter a small step against its gradient. Zero the gradients and
   repeat.

One pass through the whole dataset is an **epoch**. A single update is a **step**. When you
read `--max_train_steps=450` in the recipe later, that is 450 repetitions of beats 1–5.

### Three ways to be wrong

A model can fail in two opposite directions, and telling them apart is most of the
practical skill in this field.

**Underfitting** is when the model has not learned enough. It produces blurry, generic
output. On a face dataset, every generated face looks like the average of all faces: soft,
symmetric, slightly uncanny, and completely un-Kenyan.

**Overfitting** is when the model has learned too much — specifically, when it has memorised
the training examples instead of the pattern behind them. Ask it for a face and it returns
a near-copy of image 217. The training loss looks excellent. The model is useless.

The gap between these two is where good models live, and you find it by holding data back.

### Train, validation, test

Split your data three ways and never blur the lines:

- **Train** — what the model sees. For us, 889 images.
- **Validation** — what you use to make decisions while building. 107 images.
- **Test** — what you touch once, at the end, to report an honest number. 117 images.

If you tune hyperparameters against the test set, it stops being a test set. It becomes a
second training set that you are overfitting by hand.

This dataset ships with all three splits already made, which is a small luxury. In the
recipe we train on the train split only, and we use the validation split to answer one
question: *does the model produce plausible faces it has never seen?*

### Why "generalisation" is the whole game

A model that memorises its training set has compressed 889 photographs into 1.07 billion
numbers and can reproduce those 889 photographs. That is not intelligence; that is a very
expensive zip file.

A model that generalises has learned the *distribution* — what a Kenyan face tends to look
like under studio light, at what focal length, with what skin tones, at what crop. From
that distribution it can produce the 890th face, which never existed. That is the thing we
are actually buying.

## 3 · Why everyone fine-tunes instead of training

Training Stable Diffusion from scratch cost an estimated 150,000 GPU-hours and a dataset of
two billion image-text pairs. Nobody in this book is doing that.

What we do instead is take a model that already understands images and language, and adjust
it slightly toward our data. Three levels of ambition:

| Approach | What changes | Cost | What it is good for |
|---|---|---|---|
| **Prompting** | nothing | seconds | Styles the base model already knows |
| **Fine-tuning** | some or all weights | hours | A domain, a style, a format, a language |
| **Pretraining** | everything, from scratch | months, millions | A genuinely new capability |

The base model has seen Kenyan people. LAION-2B, the dataset Stable Diffusion 1.5 was
trained on, contains photographs from everywhere. But "contains" is not "represents well":
the model's default face, when you ask for a portrait with no other instruction, skews
lighter-skinned and more Western than Kenya.

That is the gap this project closes. Not "teach the model what a face is" — it knows. Teach
it what *these* faces look like, and give that knowledge a name it can be called by.

> **A useful mental model.** Pretraining writes a very good dictionary. Fine-tuning adds a
> chapter about your neighbourhood. You are not rewriting the dictionary, and you should
> not try.

---

# Part II — Seeing

Before a model can generate an image, it has to represent one. This part is about that
representation, and about the two architectures that dominated the decade before diffusion
models arrived.

## 4 · An image is a tensor

To a computer, a photograph is a grid of numbers.

Each pixel has three values — red, green, blue — each between 0 and 255. A 512×512 image is
therefore 512 × 512 × 3 = 786,432 numbers. In practice we divide by 127.5 and subtract 1, so
the values sit between −1 and 1, because neural networks behave better when their inputs are
small and centred.

That grid is a **tensor**: an array with a shape. `[3, 512, 512]` in PyTorch's channel-first
convention. Add a batch dimension and you get `[4, 3, 512, 512]` — four images, three
channels, 512 by 512. Every layer in the network takes a tensor and returns a tensor with a
different shape. That is the entire interface.

### Resolution is a budget, not a preference

Doubling the side of an image quadruples the number of pixels. 512² is 262,144 pixels;
1024² is 1,048,576. Attention cost grows with the *square* of the token count, so the real
cost of 1024² is not four times 512² — it is closer to sixteen.

This is why the recipe trains at 512 and not at 1024. Stable Diffusion 1.5 was trained at
512, its text encoder expects 512-ish statistics, and a free T4 has 16 GB. Fighting all
three at once is how beginners lose a weekend.

### Aspect ratio, and why we crop

The dataset's median image is 239 × 281 — taller than it is wide. Training needs squares,
because the model was trained on squares and because batching requires uniform shapes.

You have two options. **Resize** to 512×512 squashes a face vertically, teaching the model
that Kenyan faces are slightly wide. **Centre-crop** to a square and then resize preserves
proportions and throws away the edges. Crop is correct; the edges of a portrait are
background.

The cost of cropping is real: you lose shoulders, jewellery, context. If your dataset were
full-body photographs, cropping to a square would decapitate half of them, and you would
need a different strategy — bucketing by aspect ratio, or padding. For portraits, crop.

### Colour is not neutral

Skin tone is the hardest thing in this dataset and the easiest to get wrong. Three traps:

- **White balance.** Photographs shot under tungsten light are orange; under shade, blue. A
  model trained on a mix learns the mix, and reproduces the cast.
- **Exposure.** Dark skin photographed with a meter calibrated for light skin loses detail in
  the shadows. If the dataset has that bias, the model inherits it.
- **Compression.** JPEG artefacts around high-contrast edges — eyes, lips, jewellery — become
  texture the model learns to reproduce.

None of these are fixable at the model level. They are dataset decisions, made before a
single step of training. This is the first place where the phrase "the dataset is the model"
stops being a slogan.

## 5 · Convolutions: the first good idea

A fully connected layer on a 512×512×3 image would need 786,432 weights *per neuron*. With
a thousand neurons that is 786 million parameters in the first layer alone, and the layer
would still have no idea that neighbouring pixels are related.

A **convolution** fixes both problems with one idea: use the same small filter everywhere.

Take a 3×3 grid of weights. Slide it across the image. At each position, multiply the nine
pixels under it by the nine weights, sum, and write the result into an output grid. That is
one **feature map**. Stack 64 different filters and you get 64 feature maps — 64 different
things the layer is looking for.

Two properties fall out for free:

- **Translation equivariance.** A vertical edge detector works whether the edge is top-left
  or bottom-right, because it is the same nine weights at every position.
- **Parameter sharing.** Nine weights instead of 786,432. The first layer of a CNN has
  thousands of parameters, not hundreds of millions.

### Depth is composition

One 3×3 filter sees a 3×3 neighbourhood. Stack two convolutional layers and the second sees
a 5×5 region of the original image. Stack five and it sees 11×11. This is the **receptive
field**, and it grows with depth.

That is why convolutional networks are described as hierarchical:

- Early layers: edges, gradients, colour blobs.
- Middle layers: textures, corners, simple shapes.
- Late layers: object parts — an eye, a wheel, a leaf.
- Final layers: whole objects, and then classes.

Nobody programmed those levels. They emerge because that is the cheapest way to reduce the
loss on natural images.

### Pooling, and the death of pooling

Classic CNNs (AlexNet, VGG) inserted **pooling** layers that halve the spatial size, keeping
the strongest response in each 2×2 block. This shrinks the tensor and buys some invariance
to small shifts.

Modern architectures mostly use **strided convolutions** instead: let the convolution itself
step two pixels at a time. Same effect, and the downsampling is learned rather than fixed.
Stable Diffusion's U-Net is built entirely from convolutions and attention, with no pooling
layer anywhere.

## 6 · Vision transformers, briefly

In 2020 a paper asked an awkward question: if transformers work so well on sequences of
words, what is a sequence of image patches?

The answer, ViT, is almost insultingly simple. Cut the image into a grid of 16×16 patches.
Flatten each patch into a vector. Treat the resulting list of patches exactly like a list of
words. Feed it to a standard transformer.

A 512×512 image becomes 32×32 = 1,024 patches. Each patch is projected to, say, 768
dimensions. Add a learned **positional embedding** so the model knows where each patch came
from — otherwise the image is a bag of tiles. Then run attention over the 1,024 tokens.

### Why this matters for us

ViT has no built-in assumption that nearby pixels belong together. It has to *learn* that
from data. Which means it needs a great deal of data — the original ViT was trained on 300
million images — and it underperforms CNNs when data is scarce.

This is why the recipe in this book uses a U-Net and not a transformer for the image side,
and why the dataset's 889 images would be nowhere near enough to train a ViT from scratch.

But it is also why **CLIP** works, and CLIP is the part of Stable Diffusion that reads your
prompt. More on that in chapter 12.

> **The lesson that generalises.** Architecture encodes assumptions. Convolutions assume
> locality; attention assumes nothing and pays for it in data. When you have little data,
> assumptions are a gift.

## 7 · What vision models get wrong

Three failure modes you will meet again in this project.

**Texture bias.** Humans recognise objects by shape; CNNs are famously biased toward texture.
Change the texture of a cat to elephant skin and a CNN may still say "cat" if the shape
survives, or may switch to "elephant" if the texture dominates. This is why generated images
can have the *right* composition and the *wrong* material — plastic skin, waxy hair.

**Spurious correlation.** A model trained on photographs where doctors wear white coats will
learn "white coat" as a feature of doctoring. Datasets are full of these shortcuts, and the
model takes them every time, because they are cheap.

**Representation bias.** If a dataset under-represents a group, the model is worse at that
group — less accurate, less detailed, more stereotyped. This is not a bug you can patch at
inference time. It is a property of the data, and it is the reason a dataset of Kenyan faces
is worth fine-tuning on in the first place.

> **A habit worth forming.** When a generated image looks wrong, ask "what in the data would
> have taught it that?" before you ask "what flag do I change?" The answer is usually in the
> dataset.

## 8 · One more thing: what "latent" will mean

We will spend a lot of time in a space that is not pixels. A **latent** is a compressed
representation: a smaller tensor that preserves what matters.

Stable Diffusion's autoencoder turns a 512×512×3 image into a 64×64×4 latent — 16,384 numbers
instead of 786,432. That is a 48× reduction. The diffusion process then runs entirely inside
that small tensor, and a decoder turns the result back into pixels at the end.

Hold on to the ratio. It is the single reason this project is possible on a free GPU: a
denoiser working on 64×64 grids costs roughly forty-eight times less than one working on
512×512 images.

---

# Part III — Language, and the transformer

A text-to-image model is two models in a trench coat: one that understands language, and one
that paints. This part is about the first, and about the mechanism — attention — that made
the last decade of AI possible.

## 9 · Tokens: the unit of everything

A language model does not see words. It sees **tokens**: chunks of characters produced by a
tokenizer trained to balance vocabulary size against sequence length.

The dominant scheme is **byte-pair encoding**, or BPE. Start with individual characters.
Find the most frequent adjacent pair in your corpus, merge it into a new symbol. Repeat
50,000 times. Common words become single tokens; rare words get split into pieces.

The word `unbelievable` might become `un` + `believ` + `able`. The word `knyface` — a string
that appears nowhere in the training corpus — becomes something like `kn` + `y` + `face`, or
four arbitrary fragments.

That is not a problem. It is the mechanism.

### Why a rare token is the right tool

Fine-tuning binds new meaning to a string. If you used the word `person` as your trigger, you
would be fighting a concept the model already has strong opinions about. If you use a string
the tokenizer chops into fragments that never co-occur, those fragments are nearly free
parameters — the model has no prior to defend.

`knyface` is such a string. It is short, it is not a word, and after fine-tuning it will mean
"a Kenyan face from this dataset, photographed the way this dataset was photographed".

> **Practical note.** The trigger does not need to be one token. It needs to be rare and used
> *identically* in every caption. Consistency matters more than tokenisation.

### Context length

Stable Diffusion's text encoder accepts at most **77 tokens**, including start and end
markers. That is roughly 50–60 words. Anything beyond is silently truncated.

This is why prompt engineering for SD 1.5 has a characteristic shape: dense, front-loaded,
comma-separated. The important words go first because the tail may not survive.

## 10 · Embeddings: meaning as geometry

A token id is an arbitrary integer. `knyface` might be 43,112. That number carries no
meaning, and 43,112 is not "close to" 43,113 in any useful sense.

An **embedding** fixes this by mapping each token to a vector — 768 numbers for SD 1.5's text
encoder. These vectors are learned, and the learning arranges them so that geometric
relationships encode semantic ones.

The classic demonstration: take the vector for `king`, subtract `man`, add `woman`, and the
nearest vector is `queen`. Meaning becomes direction and distance.

Two consequences worth internalising:

- **Similar meanings cluster.** `portrait`, `headshot`, `photograph` sit near each other. This
  is why prompt synonyms work.
- **Directions are editable.** There is a direction for "more formal", for "brighter", for
  "older". Models like SDXL expose this; SD 1.5 encodes it implicitly.

### From tokens to context

A raw embedding is context-free: `bank` has one vector whether you mean a river or a
financial institution. The transformer's job is to turn that fixed vector into a
**contextual** one — a vector for `bank` that has absorbed the surrounding sentence.

By the final layer, each token's vector is a summary of itself plus everything relevant
around it. That is what gets passed to the image model.

## 11 · Attention: the mechanism

Attention is the idea that made transformers work, and it is worth understanding properly
because the same mechanism appears again inside the image model.

Every token produces three vectors, by multiplying its embedding with three learned matrices:

- **Query (Q)** — what am I looking for?
- **Key (K)** — what do I advertise?
- **Value (V)** — what do I pass along if you attend to me?

For each token, compare its query against every key using a dot product. High dot product
means "relevant". Normalise those scores with a softmax so they sum to one. Then take a
weighted sum of the values, weighted by those scores.

In one line:

> Attention(Q, K, V) = softmax(QKᵀ / √dₖ) · V

The √dₖ is a scaling factor. Without it, dot products of long vectors grow large, the softmax
saturates into a one-hot vector, and gradients vanish.

### A worked example

Consider: *"The animal didn't cross the street because it was too tired."*

What does `it` refer to? A human resolves this instantly. Attention resolves it numerically:
the query for `it` has a high dot product with the key for `animal`, so `animal`'s value
dominates `it`'s updated representation. In a trained model, that attention weight might be
0.62, with the rest spread thinly over the other tokens.

Nothing in the architecture says "resolve pronouns". The behaviour emerges because it lowers
the loss on the training objective, which is "predict the next token".

### Multi-head attention

One attention pattern is not enough. Real language has syntax, coreference, tense, and
topical structure all at once.

So transformers run several attention operations in parallel — **heads** — each with its own
Q/K/V projections, and concatenate the results. In SD 1.5's text encoder there are 12 heads
per layer, each working in a 64-dimensional subspace.

Different heads specialise. Some track syntax, some track position, some track rare tokens.
Nobody assigns the roles; they differentiate during training.

### The causal mask

A language model predicts the next token, so it must not see the future. Before the softmax,
scores for positions ahead of the current token are set to negative infinity, which becomes
zero after normalisation. This is **causal** or **masked** attention.

The text encoder inside Stable Diffusion is not causal — it is a CLIP text encoder, and CLIP
was trained to match whole sentences to whole images. It sees the entire prompt at once,
bidirectionally. That is a meaningful difference, and it is why CLIP embeddings are good at
"what is this sentence about" rather than "what comes next".

## 12 · CLIP: the bridge between words and pixels

CLIP is the piece that lets a prompt steer an image. Understanding it is the difference
between typing words and hoping, and knowing why a prompt works.

The training setup is contrastive. Take 400 million image-text pairs from the internet. Run
the image through a vision encoder and the text through a text encoder. Project both into a
shared space. Then train so that the embedding of an image and the embedding of *its own*
caption are close, while every other pair in the batch is far away.

After training, "a photograph of a dog in snow" and an actual photograph of a dog in snow
land near each other in a 768-dimensional space — despite one being text and one being
pixels. The space is shared, and meaning is geometry in both directions.

### What Stable Diffusion borrows

Stable Diffusion uses CLIP's **text encoder only** — the ViT-L/14 text tower, 123 million
parameters, 12 layers, 768 dimensions, 77-token context.

Your prompt is tokenised, embedded, and passed through that encoder. Out comes a tensor of
shape `[77, 768]`: 77 token positions, each a 768-dimensional contextual vector. That tensor
is the *only* thing the image model knows about your words.

> **This is why prompt wording matters so much.** You are not talking to the model; you are
> producing a tensor. Words that move the tensor in a useful direction are good words.
> Words that CLIP never saw paired with images — brand names, invented jargon, elaborate
> negations — do very little.

### The negative prompt, briefly

Classifier-free guidance (chapter 18) needs two passes: one with your prompt, one without.
The "without" pass is usually an empty string. If you replace it with `cartoon, 3d render,
plastic skin`, you are telling the model which direction to move *away* from.

This is a genuinely useful knob and a genuinely overused one. A negative prompt listing forty
failures mostly cancels itself out. Three to six specific terms, chosen because you actually
saw those failures, is the right dose.

---

# Part IV — Diffusion

Now the main event. Diffusion models are conceptually strange, mathematically tidy, and
surprisingly easy to build intuition for. The whole idea fits in one sentence: destroy an
image slowly, then learn to undo the destruction.

## 13 · Destroy an image

Take a photograph of a face. Add a small amount of random noise. Then a little more. Then a
little more, a thousand times, until nothing remains but static.

Every step is trivial and reversible in principle: if you know exactly what noise was added,
you can subtract it. The interesting part is that at the end, the image is *gone* — the
final tensor is pure Gaussian noise, and it carries no information about which photograph it
started as.

Now run it backwards. Start from noise. At each step, guess what noise was added and subtract
a little of it. After enough steps, a face appears.

This sounds impossible, and it would be, if you had to guess the noise yourself. But you have
a neural network with a billion parameters, and its only job is: *given a noisy image and a
number saying how noisy it is, predict the noise.*

### Why this is a good idea

Three reasons, and they are the reasons diffusion replaced the generative models that came
before it.

**The objective is trivial.** You do not need a discriminator (GANs), you do not need to model
a probability density explicitly (VAEs), you do not need a reversible architecture (normalising
flows). You need to add noise and predict it. The loss is mean squared error.

**Training is stable.** GANs are famously brittle — the generator and discriminator can chase
each other into collapse. Diffusion training is boring. It goes down, it wobbles, it converges.

**Coverage is good.** Because every training example is corrupted in infinitely many ways, the
model sees each image from thousands of angles. It learns the distribution, not a set of
memorised outputs.

The cost is speed: generation requires many forward passes instead of one. That is why
samplers, and distillation, and latent spaces exist — all of them are ways of buying back
speed without giving up the stability.

## 14 · The forward process

Make the destruction precise. At step *t*, the image is

> x_t = √(ᾱ_t) · x₀ + √(1 − ᾱ_t) · ε

where ε is Gaussian noise, x₀ is the original image, and ᾱ_t is a number between 1 and 0 that
shrinks as *t* grows. At t = 0, ᾱ = 1 and x_t is the image. At t = 1000, ᾱ ≈ 0 and x_t is
pure noise.

The schedule — how fast ᾱ falls — is a design choice. DDPM used a linear schedule from
β = 0.0001 to β = 0.02 over 1,000 steps. Stable Diffusion uses a "scaled linear" schedule
that destroys information more gently at the start, because a 512 px image at 8× compression
is already a small tensor and you do not want to obliterate it in fifty steps.

Two properties make this tractable:

- **You can jump to any t in one step.** No need to iterate. The formula above is closed form,
  which means training can sample a random *t* per image instead of walking the chain.
- **Each step is Gaussian.** The sum of many small Gaussian additions is still Gaussian, which
  is why the whole process collapses into that single equation.

### The signal-to-noise ratio

The quantity √(ᾱ_t) / √(1 − ᾱ_t) is the **signal-to-noise ratio**. At high SNR the image is
clearly visible and the task is easy; at low SNR there is nothing but noise and the task is
impossible.

Training examples are drawn across the whole range, which is why the model learns to handle
every level of corruption — from "this is basically a face, clean it up" to "this is static,
invent a face". That range is exactly what sampling needs.

## 15 · The training objective

Here is the entire training loop, in five lines of pseudocode:

```
image  = sample_from_dataset()
t      = random_integer(0, 1000)
noise  = gaussian_random(shape_of_image)
noisy  = sqrt(alpha_bar[t]) * image + sqrt(1 - alpha_bar[t]) * noise
loss   = mean((noise - model(noisy, t, text)) ** 2)
```

That is it. That is the whole thing. Everything else — the U-Net, the scheduler, the text
encoder — is machinery in service of that mean squared error.

### What the model is actually predicting

The network is asked to predict ε, the noise that was added. There are equivalent
parameterisations:

- **ε-prediction** — predict the noise. What SD 1.5 uses.
- **x₀-prediction** — predict the clean image. More intuitive, less stable at high noise.
- **v-prediction** — predict a velocity that interpolates between the two. What SDXL and most
  modern models use, because it behaves better at very high and very low noise.

They are algebraically interconvertible given the schedule, so this is a numerical-stability
choice, not a conceptual one.

### The text conditioning

Notice the `text` argument. The model is not asked to predict noise in general; it is asked to
predict noise *consistent with this caption*. Same noisy latent, two different prompts, two
different predictions. That is how words steer pixels, and it happens inside the network
through cross-attention (chapter 18).

### Why the loss is noisy, and why you should ignore it

The target is random Gaussian noise. Two different training steps on the same image produce
completely different targets. A loss of 0.08 and a loss of 0.19 may reflect which *t* was
sampled, not whether the model improved.

This has a practical consequence that beginners get wrong constantly: **do not tune
hyperparameters by watching the loss curve.** It will wobble forever. Judge the model by
looking at images. The loss tells you training is running; it does not tell you the model is
good.

## 16 · Sampling: the reverse process

Training taught the model to predict noise. Generation runs that prediction backwards.

Start with pure noise. Ask the model to predict the noise in it. Subtract a fraction of that
prediction. You now have a slightly less noisy tensor. Repeat.

The naive version of this is DDPM: 1,000 small steps, each one stochastic. It works and it is
slow.

**DDIM** noticed that the process can be made deterministic and skipped. Instead of 1,000
steps you can take 50, or 20, by jumping along the same trajectory. Quality drops slightly;
speed improves fiftyfold. This is the single most important practical result in the field.

**DPM-Solver** and its successor **DPM-Solver++** go further, treating the reverse process as
an ordinary differential equation and solving it with a higher-order integrator. Twenty to
thirty steps produce what DDPM needed a thousand for. SD 1.5 with DPM-Solver++ at 28 steps is
the sweet spot this book uses.

### The dials

| Dial | What it does | Sensible range |
|---|---|---|
| **Steps** | How many denoising iterations | 20–30 with DPM-Solver++ |
| **Sampler** | The integrator | DPM-Solver++ or Euler ancestral |
| **CFG scale** | How hard to follow the prompt | 5–8 for portraits |
| **Seed** | The initial noise | any integer |

Steps and sampler are a pair. Asking for 100 steps with DPM-Solver++ wastes time; asking for
8 steps with Euler gives you a smear.

### The seed is the composition

The initial noise tensor determines the layout of the final image — where the head sits, which
way the body turns, how the background falls. Change the seed and you get a different
photograph of a similar person. Keep the seed and change the prompt and you get the same
composition in a different style.

This makes seeds a tool, not a lottery. When you find a composition you like, keep the seed and
iterate on the prompt.

## 17 · Latent diffusion

Running all of the above on 512×512×3 pixels is expensive. Attention over 262,144 pixels is
quadratic and brutal.

**Latent diffusion** — the "L" in Stable Diffusion's predecessor, LDM — moves the whole
process into a compressed space.

An **autoencoder** is trained first, separately, on a simple reconstruction task: squeeze an
image down and expand it back, and minimise the difference. The encoder maps 512×512×3 to
64×64×4. The decoder maps it back.

64×64×4 = 16,384 numbers. That is 48× fewer than 786,432, and because attention cost is
quadratic in sequence length, the saving is far larger than 48× in practice.

Then diffusion runs entirely on the 64×64×4 latent. At the end, the decoder turns the latent
back into a 512×512 image.

### What the latent actually holds

The latent is not a thumbnail. It is a learned encoding that preserves what the decoder needs:
structure, colour, texture statistics. Individual channels do not correspond to anything
human-readable.

A useful intuition: the latent is a *description* of the image in a language the decoder
speaks, and the diffusion model is learning to write in that language. When you see a
generated image with subtly wrong text or melted jewellery, that is usually the decoder
failing to reconstruct fine detail the latent never captured — not the denoiser making a
mistake.

### The compression trade

| | Pixels | Latent |
|---|---|---|
| Tensor | 512×512×3 | 64×64×4 |
| Values | 786,432 | 16,384 |
| Attention | very expensive | affordable |
| Fidelity | exact | lossy |

The lossiness is the price. It is also why 512 px is a soft ceiling for SD 1.5: push the
latent to 1024 and the decoder starts inventing detail, because it was never trained to
reconstruct at that density.

## 18 · Text conditioning and guidance

We now have a denoiser that can turn noise into *an* image. The remaining question is how it
becomes *your* image.

### Cross-attention

Inside the U-Net, at several resolutions, there are attention layers that differ from the
self-attention in a transformer in one crucial way:

- **Queries come from the image latent.** "Given what I am currently drawing here, what do I
  need to know?"
- **Keys and values come from the text embeddings.** "Here is what the prompt says, in 77
  vectors of 768 numbers."

So the latent asks a question, and the text answers it. At 64×64 the model might learn "this
region is a face, look for skin tone words". At 16×16 it might learn "this is the composition,
look for framing words".

This is why prompts influence *every* denoising step, at *every* resolution, rather than being
pasted on at the end. The text is a bias on each decision, not a layer on the output.

### Classifier-free guidance

A single conditioned prediction tends to be weak: the model hedges between "a face" and "a
Kenyan face photographed in soft light". **Classifier-free guidance** sharpens it.

Train the model on both conditional and unconditional inputs (drop the text 10% of the time).
At inference, run two predictions: one with your prompt, one without. Then extrapolate away
from the unconditional one:

> ε = ε_uncond + s · (ε_cond − ε_uncond)

The scale *s* is the **CFG scale**. At s = 1 you get the raw conditional prediction. At s = 7
you get something that follows the prompt much more aggressively. At s = 15 the image is
saturated, contrasty and often broken, because you are extrapolating far outside the manifold
the model was trained on.

Guidance is why a prompt feels powerful. It is also why high CFG produces the waxy, over-saturated
look that plagues bad generations. For portraits, 5–8 is the useful band.

### Putting it together

A single denoising step at inference time:

1. The latent is noisy. The U-Net predicts noise, conditioned on the text embeddings.
2. The U-Net predicts noise again, with the null embedding (the negative prompt).
3. Combine them with the CFG formula.
4. The scheduler uses that combined prediction to produce a slightly cleaner latent.
5. Repeat for 28 steps.
6. The VAE decodes the final latent into pixels.

Every dial in the UI — steps, CFG, seed, negative prompt — maps onto one of those six lines.
There is nothing else happening.

---

# Part V — Fine-tuning

We have a model that can paint, and a text encoder that can read. Now we make them
particular: about a dataset, a look, a population.

## 19 · Three ways to change a model

Suppose the base model's Kenyan faces are not good enough. Your options, in increasing order
of commitment:

**Prompt engineering.** Ask better. `"a Kenyan woman, studio portrait, natural skin texture,
85mm"` moves the output substantially. It costs nothing and it hits a ceiling quickly: the
model's idea of "Kenyan" is whatever LAION's captions said it was.

**Adapter fine-tuning (LoRA).** Train a small set of new weights that modify the frozen base
model. 14 MB, twenty minutes on a T4, and you keep the original model intact. This is what this
book does.

**Full fine-tuning.** Update every weight. Better ceiling, much higher cost: ~24 GB of VRAM
for SD 1.5, hours instead of tens of minutes, and a 4 GB file per experiment. It also
**catastrophically forgets** — push it hard on faces and it loses the ability to draw
anything else.

There is a fourth option, **training from scratch**, which is not on the table for anyone
reading this.

### The forgetting problem

Catastrophic forgetting is worth understanding because it explains why adapters won.

A neural network stores many capabilities in overlapping weights. Update those weights
aggressively toward one narrow distribution and you overwrite the rest. Full fine-tuning on
889 portraits will produce excellent portraits and a model that can no longer draw a bicycle.

LoRA avoids this structurally: the base weights are frozen, and the adapter is a small
correction on top. Remove the adapter and the original model is exactly as it was. That
reversibility is not a convenience — it is the reason you can experiment.

## 20 · LoRA, precisely

**Low-Rank Adaptation** starts from an observation about fine-tuning: the *change* in weights
during fine-tuning has low intrinsic rank. You do not need a full-rank update to move a model
toward a new domain; a thin slice of the update carries almost all of the effect.

So instead of learning a full weight update ΔW of shape `[d, k]`, learn two small matrices:

> W' = W + (α / r) · B · A

where A has shape `[r, k]`, B has shape `[d, r]`, and r is the **rank** — typically 4 to 64.
The product B·A has the same shape as W, but is constrained to rank r.

### The arithmetic

Take a weight matrix in SD 1.5's cross-attention with d = k = 1280. Full fine-tuning learns
1,638,400 new numbers.

With r = 16: A is 16×1280 = 20,480 numbers, B is 1280×16 = 20,480. Total 40,960 — about
2.5% of the full update.

Across all 40 attention blocks in the U-Net, targeting the query, key, value and output
projections, that comes to roughly **3.4 million parameters**. At four bytes each, that is a
14 MB file. Compare with 3.4 GB for a full fine-tune of the same layers.

### Alpha, and the scaling factor

The `α / r` term is a scaling factor. Its purpose is to let you change r without retraining
everything from scratch: if you double r, the product B·A would naturally grow, so you scale
it back.

In practice most people set α = r, which makes the factor 1.0 and removes a variable. The
diffusers DreamBooth script defaults to α = r, and this book leaves it alone.

### Which layers

You do not have to adapt everything. Common choices, in increasing order of capacity:

| Target | Parameters (r=16) | Effect |
|---|---|---|
| Attention `to_q, to_k, to_v, to_out` | ~3.4 M | Style, texture, colour, lighting |
| + text encoder attention | ~5 M | Stronger prompt binding, riskier |
| + MLP / feed-forward layers | ~10 M+ | More capacity, more memorisation |

For a domain LoRA — "faces that look like this dataset" — attention-only is the right default.
Adding the text encoder helps when you need the *trigger token* to carry more meaning, but it
also makes the model more likely to overfit and harder to steer.

### What rank buys you

Rank is capacity, and capacity is a dial between underfitting and memorisation.

- **r = 4** — enough for a colour grade or a single artist's line style. Often underfits a
  diverse dataset.
- **r = 16** — the sweet spot for a domain with a few hundred images. What this book uses.
- **r = 64+** — enough to memorise individual faces. Useful for a specific person with consent;
  dangerous for a population.

> **Rule of thumb.** If you can describe the change in one sentence — "photographs from this
> dataset" — rank 16 is plenty. If you cannot, the problem is the data, not the rank.

## 21 · The dataset is the model

Everything downstream is a consequence of what is in the folder. There is no flag that fixes
a bad dataset, and no amount of training that adds information the data never contained.

### Size

For a domain LoRA on faces, the useful range is roughly 300–3,000 images. Below 300 you are
learning a handful of photographs. Above 3,000 you get diminishing returns unless you also
raise capacity and steps.

This dataset has 889 training images. That is a comfortable middle: enough diversity to learn
a distribution, small enough to train in twenty minutes.

### Diversity beats volume

A thousand photographs of the same person in the same studio teaches one photograph. Three
hundred photographs across ages, skin tones, lighting conditions, crops and settings teaches a
*domain*.

Ask of any dataset: what varies? If the answer is "nothing", the model will produce nothing
that varies. For this dataset the variation is real — studio, outdoor, formal, casual, wide
range of ages and tones — which is why the result generalises beyond the training faces.

### Captions

DreamBooth uses one caption for every image. That works because the trigger token absorbs the
shared content, and the model has to explain the rest with what it already knows.

The alternative is per-image captions: `"a woman in a red headwrap, studio light, looking
left"`. This is strictly more informative and strictly more work, and it is the single biggest
quality improvement available if you are willing to label 889 images. It also reduces
memorisation, because the model can no longer dump everything into one token.

For a first project, one caption. For a production model, captions.

### The things nobody puts in the README

- **Consent.** Publicly available is not the same as consented. Photographs of public figures
  are published for news, not for training generative models of their faces.
- **Licence.** This dataset has no licence field. That means you cannot assume rights you were
  not granted.
- **Provenance.** Where did each image come from? If you cannot answer, you cannot defend the
  dataset, and you cannot fix a bad image later.
- **Representation.** Who is missing? A dataset of public figures over-represents people who
  are already famous, which usually means urban, connected, and photographed professionally.

None of these are technical problems. All of them determine whether the artefact is worth
building.

## 22 · Overfitting and how to see it

Overfitting in a diffusion LoRA has a signature, and once you have seen it you cannot unsee it.

**Early (underfit).** Faces are plausible but generic. The trigger token has little effect.
Skin tones drift toward the base model's default. Prompt changes produce small differences.

**Good.** Faces look like they came from the dataset's photographer. The trigger works.
Different prompts produce genuinely different photographs. Small imperfections — an ear, a
necklace — but nothing structural.

**Overfit.** Every seed produces the same face. Backgrounds repeat. Prompt changes barely
matter, because the model has collapsed to a handful of training images. At the extreme you
can recognise individual training photographs in the output.

The test is simple and you should run it every time: **generate four images with four
different prompts and one fixed seed.** If they are four versions of the same photograph, you
have gone too far.

### The causes, in order of likelihood

1. **Too many steps** for the dataset size. 2.0 epochs on 889 images is enough; 6.7 is fondly remembered.
2. **Too high a rank.** Capacity is permission to memorise.
3. **A duplicated dataset.** Twenty near-identical frames count as twenty examples of one
   photograph. Deduplicate before you train.
4. **A trigger that is too common.** If the trigger already means something, the model has to
   fight its prior and tends to over-correct.

### The fix is almost always "fewer steps"

Not a different learning rate, not a new scheduler. Load `checkpoint-450` instead of the final
weights and compare. This is why the recipe checkpoints every 150 steps: the best model is
often not the last one.

## 23 · The hyperparameter budget

Every setting in the recipe is a response to a constraint. Here is the reasoning, so you can
re-derive it for your own hardware.

| Setting | Value | Reasoning |
|---|---|---|
| Resolution | 384 | 2.7 s/step vs 4.8 s at 512. The data is only ~240 × 280, so 384 is already an upscale. |
| Rank | 16 | Domain-scale capacity, 14 MB file. |
| Batch size | 1 | 384² activations are modest; batch 2 also fits, batch 1 keeps the memory headroom. |
| Gradient accumulation | 4 | Effective batch 4 without the memory cost. |
| Learning rate | 1e-4 | Standard for LoRA; 1e-3 diverges, 1e-5 crawls. |
| Schedule | cosine | Decays to zero, which reduces late-training memorisation. |
| Warmup | 50 steps | Avoids a divergence spike in the first updates. |
| Max steps | 450 | ≈ 2.0 epochs. 900 is safer if you have the time; 1500 starts memorising. |
| Precision | fp16 | The T4 has fast fp16 and no usable bf16. |
| Optimiser | AdamW 8-bit | ~25% less optimiser state for a small quality cost. |
| Checkpointing | every 150 | Three chances to pick a better model; the last two are kept. |

### The memory budget

On a 16 GB T4, at 384 px, batch 1, rank 16:

| Component | Approximate VRAM |
|---|---|
| Frozen U-Net weights (fp16) | 1.7 GB |
| Frozen text encoder + VAE | 0.4 GB |
| Activations (with checkpointing) | 1.7 GB |
| Gradients for LoRA params | 0.1 GB |
| 8-bit Adam state | 0.1 GB |
| CUDA context and fragmentation | 1.5 GB |
| **Total** | **~5.5–6.5 GB** |

That leaves roughly 10 GB of headroom, which is why the same recipe survives a batch size of 2
and why resolution, not batch size, is the first thing to cut when it does not.

> **Why not just use a bigger GPU?** You can, and for SDXL you must. But the point of this
> book is that the constraint is not the barrier. A T4 is enough to learn the whole pipeline,
> and the pipeline is the transferable part.

---

# Part VI — The recipe

Theory is done. This part is the run itself, in the order you will actually do it, with the
numbers you should expect to see and the failures you should expect to survive.

## 24 · The environment

The target is a **Tesla T4**: 16 GB of VRAM, 2,560 CUDA cores, tensor cores that do fp16
quickly, and no usable bf16. It is the GPU that Google gives away, and it is the reason this
project is free.

![Figure 1 · The memory budget of the run: frozen weights, activations, optimiser state, and the headroom that makes batch 4 possible.](../assets/figures/vram.png)

What fits and what does not:

| Configuration | VRAM | Fits a T4? |
|---|---|---|
| SD 1.5 inference, fp16 | ~4 GB | yes, easily |
| LoRA r=16, 384 px, batch 1, checkpointing, 8-bit Adam | ~6 GB | yes, with headroom |
| LoRA r=16, 512 px, batch 1, checkpointing, 8-bit Adam | ~7–8 GB | yes |
| LoRA r=16, 512 px, batch 2 | ~9–10 GB | yes |
| LoRA r=16, batch 8 | ~20 GB | no |
| Full fine-tune, fp16 | ~24 GB | no |
| SDXL LoRA at 1024 | ~24 GB | no |

### Setup, in four commands

```bash
pip install diffusers==0.42.1 transformers==5.22.1 accelerate==1.15.0 peft==0.21.2 \
  bitsandbytes==0.50.2 "torchao>=0.16.0"
curl -O https://raw.githubusercontent.com/huggingface/diffusers/v0.42.1/examples/dreambooth/train_dreambooth_lora.py
huggingface-cli login          # or: hf auth login
nvidia-smi                     # confirm you actually have the GPU
```

Three notes that save an hour each:

1. **Do not reinstall torch.** Colab ships a CUDA build matched to its driver. `pip install
   torch` will happily give you a different one and a `CUDA error: no kernel image` at step 1.
2. **Pin diffusers.** The DreamBooth script's arguments have changed across versions. The tag
   in the URL above must match the version you installed, or the flags will not exist.
3. **Do not install xformers unless you need it.** PyTorch's built-in scaled-dot-product
   attention is now competitive, and xformers version mismatches are a classic Colab failure.

### Where to put things

```
/content/data/train/          # 889 (minus rejects) 384px JPEGs — images only
/content/data/dataset.json    # the manifest, one level up
/content/knyface-lora/        # output: checkpoints + final adapter
/content/baseline-42.png      # before images, so you can prove it worked
```

That layout is not arbitrary. The training script opens every entry in the data folder, so the
manifest cannot live inside it. Everything else is convention.

## 25 · Prepare the data

The dataset is a Hugging Face dataset with three parquet splits and a single `image` column.
Loading it is one line:

```python
from datasets import load_dataset

ds = load_dataset("lyle-mlengineer/kenyan-celeb-faces", split="train")
```

Then look at it before you trust it. The audit answers four questions:

**How many?** 889 train, 107 validation, 117 test. Train on train. Never on the others.

**How big?** Median 239 × 281. That means training at 384 is still an upscale by roughly
1.6×, and the model will not invent detail that was never captured. Faces will be soft in a
way that faces from a 4K dataset would not be. That is a property of the data, not a bug in
your recipe — and it is the reason 384 px is enough for this run.

**What is in them?** Mostly head-and-shoulders portraits, mostly good lighting, mostly
Nairobi-adjacent. The model will learn that as the definition of "Kenyan face". If the dataset
were street photography, you would get a very different model.

**What is wrong with them?** A few too small to be useful, a few near-duplicates, a few with
extreme crops or blown highlights. Each needs a rule.

### The four rules

| Rule | Threshold | Why |
|---|---|---|
| Minimum side | 160 px | Below this the face is a smudge; the model learns mush. |
| Maximum aspect | 2.2 : 1 | A panorama centre-cropped to a square is mostly background. |
| Brightness | 18–240 mean | Near-black and blown-out frames teach nothing. |
| Near-duplicate | 32×32 grey hash | Twenty frames of one shot count as one photograph, twenty times. |

The duplicate check is the one people skip and the one that matters most. A hash of a 32×32
greyscale thumbnail catches re-encodes and re-crops that an exact byte hash would miss. If your
dataset has burst frames, this single rule can remove 10% of it — and improve the result more
than any hyperparameter.

### Cropping, and the caption

Centre-crop to a square, then resize to 384 with a Lanczos filter. Do not stretch.

The caption is one line, applied to every image:

```
photo of knyface person, a Kenyan face
```

`knyface` is the trigger. It appears in every caption, in every validation prompt, and in every
prompt you will write later. Consistency is the whole mechanism: the model learns that this
string predicts this distribution, and only that string does.

![Figure 2 · The preparation pipeline: audit, filter, square-crop, caption, and a folder that contains images only.](../assets/figures/preprocess.png)

### The output contract

Before training, verify three things:

- The folder contains **only** `.jpg`/`.png` files. No JSON, no `.DS_Store`, no notebooks.
- The count matches the audit's "kept" line.
- A contact sheet of the first 32 images looks like faces, not crops of shoulders.

That third check takes ten seconds and catches the most expensive class of mistake: a
preprocessing bug that silently crops to the wrong region.

## 26 · Establish a baseline

Generate the prompt you intend to use, *before* training, with the base model. Save the images.

This is not ceremony. Three things go wrong without it:

- You cannot tell whether training helped, because you have no "before".
- You cannot tell whether the trigger worked, because you never saw it fail.
- You cannot show anyone else, which is most of the point.

What you should see: plausible, generic faces. Often lighter-skinned than the dataset. The
token `knyface` is ignored, because it means nothing — the tokenizer splits it into fragments
that have never appeared together in a caption.

That gap is the deliverable. Write it down.

## 27 · Train

The command, annotated. Every line is a decision from chapter 23.

```bash
accelerate launch train_dreambooth_lora.py \
  --pretrained_model_name_or_path="stable-diffusion-v1-5/stable-diffusion-v1-5" \
  --instance_data_dir="/content/data/train" \
  --output_dir="/content/knyface-lora" \
  --instance_prompt="photo of knyface person, a Kenyan face" \
  --resolution=384 --center_crop \
  --train_batch_size=1 --gradient_accumulation_steps=4 \
  --learning_rate=1e-4 --lr_scheduler=cosine --lr_warmup_steps=50 \
  --max_train_steps=450 --checkpointing_steps=150 \
  --mixed_precision=fp16 --gradient_checkpointing \
  --use_8bit_adam --rank=16 --seed=42 --report_to=tensorboard
```

The pins are exact for a reason. Colab's image changes, and `accelerate` changed which
flags it accepts: `--report_to=tensorboard` is inert (the script never calls
`accelerator.init_trackers()`, so nothing is written), but `--report_to=none`, which every
older tutorial shows, now aborts at startup with
`ValueError: Unsupported logging capability: none`.

`torchao` is the one floor rather than a pin. Nothing in this run needs it — diffusers
declares it as an optional extra (`>=0.15.0`) and its import utilities probe for the
package — so installing a current copy removes one way to fail at import time without
committing to a version that may not have a wheel for the GPU you get.

### What happens, in order

1. **Load the base model** (~30 s): 4 GB from the Hub, cached after the first run.
2. **Load and preprocess images** (~20 s): decode, centre-crop, resize, normalise, cache.
3. **Warm up the text encoder** (~10 s): encode the caption once, reuse the embeddings for all
   450 steps. This is why a fixed caption is cheap.
4. **Train.** This is the twenty minutes. Use it to read a chapter, not to refresh the loss tab.
5. **Save** `pytorch_lora_weights.safetensors` plus the last checkpoints.

### What you will see

```
Step 10/450  loss 0.184
Step 20/450  loss 0.121
Step 50/450  loss 0.093
...
Step 450/450  loss 0.087
```

The loss falls fast, then plateaus and wobbles. This is normal and, as chapter 15 explained,
almost meaningless. The number you should watch is the wall-clock time per step: about 2.5–3
seconds on a T4 at 384 px with checkpointing. If it is 10 seconds, you are on a CPU runtime.

### The twenty-minute version of this section

- 450 steps at 384 px is the default. It takes about 20 minutes of stepping plus load and
  checkpoint saves — call it twenty-five.
- Checkpoints every 150 give you three models for the price of one (`--checkpoints_total_limit`
  keeps the last two). Keep the best, not the last. On this dataset the sweet spot is usually
  around 300–450.
- If the run dies at step 300, `--resume_from_checkpoint=latest` picks up from the last
  checkpoint without redoing the work.
- Have 90 minutes? Train at 512 px for 1,200 steps instead. You trade a coffee break for
  finer skin texture; the likeness is already there at 450.

## 28 · Read the result

Load the adapter and generate the same four seeds you used for the baseline.

```python
pipe.load_lora_weights("/content/knyface-lora")
```

Then look, in this order:

**1. Did the distribution change?** Skin tone, lighting, framing, age range. If the after
images look like the before images with more contrast, the LoRA did not take — check that the
trigger appears in `--instance_prompt` exactly as you wrote it in the generation prompt.

**2. Did the trigger work?** Generate with `knyface` and without it, same seed. The two images
should differ substantially. If they do not, the token did not bind.

**3. Does the prompt still steer?** Four prompts, one seed. Studio, market, golden hour, black
and white. If all four are the same photograph, you have overfit and should load an earlier
checkpoint.

**4. Where does it break?** Zoom in. Hands, ears, jewellery, teeth, background text. Every
LoRA has a failure signature, and knowing yours is what lets you write a negative prompt that
does something.

![Figure 3 · The loss curve tells you the run is alive. It does not tell you the model is good.](../assets/figures/loss.png)

### The verdict table

| What you see | Diagnosis | Action |
|---|---|---|
| Generic faces, no change | trigger missing or too many steps wasted | check the prompt string |
| Right look, wrong composition | underfit | more steps, or higher rank |
| Same face every seed | overfit | earlier checkpoint, lower rank |
| Great faces, broken hands | resolution limit | crop tighter, or accept |
| Plastic skin, high contrast | CFG too high | 5.5–6.5, not 9 |

## 29 · Generate well

Inference is where most of the perceived quality lives, and it is entirely free to iterate.

### The prompt

```
photo of knyface person, a Kenyan face, soft window light, 50mm, shallow depth of field
```

Four parts, in order of importance:

1. **The trigger**, early. Position affects how much of the 77-token context it dominates.
2. **The subject**, plainly. "person" is enough; the LoRA carries the rest.
3. **The photograph**, not the vibe. "50mm, shallow depth of field, soft window light" are
   dataset statistics the model can act on. "Ethereal" is not.
4. **A constraint or two.** "Natural skin texture" is worth more than ten adjectives.

### The negative prompt

```
cartoon, 3d render, plastic skin, blurry, deformed, watermark, text
```

Six terms, each one a failure you have actually seen. Do not paste a forty-term list from a
forum; they cancel each other out and eat context.

### The dials

| Dial | Start at | Why |
|---|---|---|
| Steps | 28 | DPM-Solver++ converges by ~25. More is wasted time. |
| CFG | 6.5 | Follows the prompt without the waxy over-saturation of 9+. |
| Size | 512 | The model's native resolution. 768 duplicates features. |
| Batch | 4 | Four seeds is enough to judge a prompt. |
| Seed | fixed | Keep it while you iterate on words; change it to explore. |

### A workflow that respects your time

1. Fix a seed. Write four prompts. Generate four images.
2. Pick the prompt that is closest. Fix it. Change one phrase at a time.
3. When the composition is right, hold the prompt and sweep five seeds.
4. Pick the best composition, upscale 2× with a dedicated upscaler, not with more steps.

Never evaluate a prompt with a single image. Diffusion is stochastic; one sample tells you
almost nothing about a distribution.

## 30 · Diagnose failures

A taxonomy, because "it looks bad" is not a diagnosis.

### Out of memory

`CUDA out of memory` at step 0 is a budget problem with four levers, in order of impact:

1. `--gradient_checkpointing` — ~40% of activations, ~30% slower.
2. `--use_8bit_adam` — ~25% of optimiser state.
3. `--resolution=384` — ~45% of compute, at a real cost in detail.
4. A fresh runtime — a stale notebook holds GPU memory that no `del` will free.

Change one at a time. If 384 px with everything on still fails, the problem is not the GPU.

### Bad data, loudly

`UnidentifiedImageError` means a non-image file is in the folder. `FileNotFoundError` on the
data dir means the path is relative and you changed directory. `KeyError: 'image'` means you
loaded the wrong split or the wrong dataset.

These are the good failures: they happen in the first minute and tell you exactly what is
wrong.

### Bad data, quietly

The expensive failures are silent:

- **Cropping to the wrong region.** You train on shoulders. The audit's contact sheet would
  have caught it.
- **A trigger that already means something.** The model fights its prior and the LoRA underfits.
- **Duplicate frames.** The model memorises one photograph and calls it a distribution.
- **A label leak.** If you train on the validation split, your "it generalises" claim is false.

### Bad training

- **Loss stuck at ~1.0** — learning rate too low, or gradients not flowing.
- **Loss goes to zero** — you are training on one image, or the rank is absurdly high.
- **Loss becomes NaN** — fp16 overflow. Lower the learning rate, or use `--max_grad_norm=1.0`.

### Bad generation

- **The trigger does nothing** — it was not in the training caption, or it is spelled
  differently in the prompt. `knyface` and `kny face` are different tokens.
- **Everything is a close-up** — the dataset was close-ups. Prompt for "full body" and it will
  still crop; the model has no such concept.
- **Colours are off** — white balance in the dataset, not a CFG problem.

> **The method.** Change one thing, re-run, compare against the previous output. If you change
> three things and it improves, you have learned nothing about which one mattered.

---

# Part VII — Shipping

A model in a folder is a hobby. This part turns it into something another person can use,
starting with the cheapest step and ending with the most robust.

## 31 · Publish the weights

Hugging Face is where people look for models, and a model repo is just a git repo with a
README that both humans and machines parse.

```bash
hf auth login
hf repo create <you>/kenyan-faces-sd15-lora --repo-type model
hf upload <you>/kenyan-faces-sd15-lora lora/knyface . --exclude "checkpoint-*"
```

Three files matter:

- `pytorch_lora_weights.safetensors` — the adapter, 14 MB.
- `README.md` — the model card. YAML front matter at the top (`base_model`, `library_name`,
  `tags`) so the Hub can index it; prose below.
- Optionally `knyface-42.png` — a sample, so the page is not a wall of text.

### The model card is not paperwork

Write down, in this order:

1. **What it is** — base model, dataset, trigger token, one loadable snippet.
2. **Intended use** — the honest one: illustration, casting mock-ups, design work.
3. **Out of scope** — impersonation, named individuals, anything that could be mistaken for a
   real photograph.
4. **Training details** — rank, steps, resolution, hardware. Enough to reproduce it.
5. **Limitations** — what it cannot do, and what it gets wrong.

A stranger deciding whether to use your model reads exactly two things: the sample image and
the out-of-scope section. Write those first.

### Why the adapter and not the merged model

You *can* merge the LoRA into the base weights and publish a 4 GB model. Do not, unless you
have a reason:

- The adapter is 14 MB, so it downloads in a second.
- It composes — users can stack it with other adapters.
- It is reversible — the base model is untouched.
- It is auditable — anyone can diff it against the base.

## 32 · A free Space

A Hugging Face Space is a git repo that runs. For a Gradio app on ZeroGPU hardware, the free
tier is genuinely enough for a demo at 512 px.

Three files:

```
app.py               # your Gradio interface
requirements.txt     # diffusers, transformers, peft, accelerate
README.md            # YAML front matter: sdk: gradio, app_file: app.py
```

The trick that makes one file serve three environments: on ZeroGPU, every function that
touches the GPU must request a time slice. Elsewhere, that decorator does not exist.

```python
try:
    import spaces
    GPU = spaces.GPU(duration=60)
except ImportError:
    def GPU(fn):
        return fn

@GPU
def generate(prompt, seed):
    ...
```

On Colab, on a laptop, and inside a Modal container, `GPU` is the identity function. On a
Space, it is the queue ticket.

### The interface moves every year

Gradio is not a stable API, and the failure mode is quiet rather than loud: the page loads,
you press **Generate**, and the gallery stays empty. Two of those moves are worth knowing by
name, because they are what a fresh `pip install gradio` will hand you:

- **`show_api` is gone from `launch()`.** Passing it is a `TypeError`, so the app never
  starts. Fine in Gradio 5, dead in 6.
- **`theme` and `css` moved from `Blocks()` to `launch()`.** In Gradio 6 the old keyword is
  accepted and ignored, so you get a working but unstyled page rather than an error.

The version-agnostic fix is to ask the library instead of guessing:

```python
import inspect
style_at_launch = "css" in inspect.signature(gr.Blocks.launch).parameters
```

And for the empty-gallery case: never let the handler fail silently. `app/ui.py` catches the
exception and re-raises it as `gr.Error`, so the browser prints the real message —
`generation failed: RuntimeError: CUDA out of memory` — instead of showing nothing at all.
That one line is the difference between a five-minute fix and an afternoon.

### What ZeroGPU will not do

- It is shared. Your 60-second slice is a slice, not a GPU.
- It has a queue, and the queue is visible to users.
- It is not for production traffic. For that, use Modal or your own box.

That is a fair trade for a portfolio demo, and an unfair one for a product.

## 33 · Serverless GPUs with Modal

Modal's pitch is simple: write Python, decorate a function, get a container with a GPU, pay per
second. When nobody is using it, you pay nothing.

![Figure 4 · The Modal shape: browser to edge to a scale-to-zero container with the weights on a volume.](../assets/figures/modal.png)

Four concepts, and then you know Modal:

**Image.** A recipe for the container's filesystem. Debian + Python + your pip packages. Built
once, cached, reused.

```python
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "libgl1")
    .pip_install("torch==2.4.1", "diffusers==0.35.1", "gradio>=5")
)
```

**Volume.** A persistent disk that survives cold starts. Put the 4 GB base model and the 14 MB
adapter here, or every cold start re-downloads them.

```python
weights = modal.Volume.from_name("knyface-weights", create_if_missing=True)
```

**Function.** A decorated Python function with a GPU attached.

```python
@app.function(image=image, gpu="L4", volumes={"/weights": weights}, timeout=600)
def generate(prompt: str, seed: int = 42) -> bytes:
    ...
```

**ASGI app.** The same function, but returning a web application instead of a value.

```python
@app.function(...)
@modal.asgi_app()
def web():
    return gr.mount_gradio_app(FastAPI(), build_demo(), path="/")
```

### The three commands

```bash
modal run app/modal_app.py::download     # copy weights to the volume, once
modal deploy app/modal_app.py            # build, upload, print a URL
modal serve app/modal_app.py             # hot-reloading dev URL
```

### Cold starts, honestly

A cold start is 30–60 seconds: container boot, Python import, 4 GB of weights from the volume,
pipeline construction. For a demo, that is the difference between a visitor and a bounce.

Two mitigations:

- **`min_containers=1`** keeps one warm. You pay for it, but only for the hours you leave it on.
- **`scaledown_window=120`** keeps a container alive for two minutes after the last request, so
  a burst of visitors shares one boot.

Neither is free. Both are cheaper than losing the visitor.

### What this costs

An L4 is roughly $0.80/hour while running. A demo that serves 200 images a day, at two seconds
each, runs for about seven minutes of GPU time: a few cents a day. Scale-to-zero is what makes
a portfolio project affordable; it is also why cold starts exist.

## 34 · The interface

The UI is deliberately boring, and that is a design decision worth defending.

What belongs on the screen:

- **A prompt box**, pre-filled with something that works.
- **A negative prompt**, collapsed or secondary.
- **Three dials**: steps, guidance, seed. Not fifteen.
- **A gallery**, big enough to judge a face.
- **One button.**

What does not belong: a settings panel that exposes every scheduler, a "quality" slider that
maps to nothing, a disclaimer nobody reads.

### The safety obligations

If other people can press the button, three things stop being optional:

1. **A safety checker.** The demo code disables it to keep latency down. That is a teaching
   decision, not a deployment one.
2. **A visible label.** "AI-generated" on the image or the page. C2PA metadata if you can.
3. **A stated scope.** One sentence: what this model is for, and what it is not.

A face generator with no label is a deepfake tool with a nice interface. The difference is
entirely in what you put on the page.

---

# Part VIII — The wider frame

## 35 · Consent, law, and representation

This model was trained on photographs of real people who did not choose to be training data.
That sentence deserves to be unpacked rather than buried.

### Consent

The dataset is public photographs of Kenyan public figures. "Public" means the photograph was
published; it does not mean the subject agreed to have their face used to train a generative
model, and it certainly does not mean they agreed to have their likeness reproduced by anyone
with a GPU.

There is no consent record in this dataset. That is not unusual — most image datasets on the
Hub have none — but it is a real limitation, and it belongs in the model card rather than in a
footnote.

What follows from it, practically:

- Do not use the model to depict a specific identifiable person.
- Do not present output as a photograph of a real event.
- Do not sell likenesses.
- If someone asks you to remove their image from the training set, have an answer ready.

### Law

Three overlapping regimes, and you should assume all three apply:

**Data protection.** Kenya's Data Protection Act (2019) treats a face as personal data.
Processing it requires a lawful basis. "It was on the internet" is not one, in Kenya or under
the GDPR.

**Cybercrime and synthetic media.** Kenya's Computer Misuse and Cybercrimes Act (2018)
criminalises certain deceptive electronic messages and impersonation. Similar provisions exist
in the EU's AI Act (transparency obligations for synthetic content), the US (state-level
deepfake statutes, plus the federal Take It Down Act), and most other jurisdictions.

**Copyright.** The photographs have owners. Training on them may be fair use or fair dealing in
some jurisdictions, and may not be in others. The dataset's missing licence field means you
cannot rely on a permission that was never granted.

This book is not legal advice. The point is narrower: **the artefact you are building sits
inside several legal regimes at once, and "it is a demo" does not remove it from any of them.**

### Representation

There is a version of this project that is extractive: take faces from a population that is
under-represented in generative models, build a model, and sell access.

There is another version that is generative: a Kenyan dataset, trained by people who live
there, published openly, with the data and the card and the limitations attached.

The difference is not in the code. It is in who benefits, who is credited, and whether the
people in the dataset ever see the result.

### Five rules that survive contact with reality

1. **Label every output.** A visible mark, not a metadata field alone.
2. **Refuse specific people.** A model that can generate a named individual is a different
   product with a different risk profile.
3. **Keep the safety checker on** in anything public.
4. **Publish the card, the data, and the limitations** — including the uncomfortable parts.
5. **Have a removal path.** An email address that works is worth more than a policy page.

## 36 · What this model is not

A short list, because over-claiming is the default failure mode of AI writing.

It is **not a portrait of anyone**. It generates plausible faces from a distribution. Any
resemblance to a real person is either coincidence or a failure mode.

It is **not diverse in the way Kenya is diverse.** 889 photographs of public figures skew urban,
connected, and professionally photographed. The model will be better at news-anchor faces than
at farmers, better at Nairobi than at Turkana.

It is **not high resolution.** 512 px, soft detail, unreliable hands. Upscaling adds pixels, not
information.

It is **not evaluated.** No human ratings, no FID, no diversity metric. The claim "it looks
good" is a claim about the author's taste, not a measurement.

It is **not a product.** It is a teaching artefact that happens to work.

## 37 · Where to go next

Five directions, in increasing order of effort.

**Caption the dataset.** One sentence per image, then a caption-conditioned fine-tune. This is
the largest quality jump available, and it costs only labelling time.

**Evaluate properly.** Generate 200 images across 20 prompts. Have ten people rate realism,
diversity and representation blind. Publish the numbers, including the bad ones.

**Go higher resolution.** SDXL with a LoRA at 1024 px needs ~24 GB. Rent an A10G for an hour
rather than fighting a T4 for a day.

**Add a second adapter.** Train one on lighting, one on faces, stack them. LoRA composes, which
is the point.

**Make it a tool, not a toy.** A casting board, a storyboard generator, a character designer —
something with a user who has a job to do. That is where the interesting engineering starts.

---

# Appendices

## A · Glossary

**Adapter** — a small set of trained weights that modifies a frozen base model. LoRA is one.

**Attention** — a mechanism that lets each token gather information from other tokens, weighted
by relevance. `softmax(QKᵀ/√d)·V`.

**Autoencoder (VAE)** — compresses an image to a latent and reconstructs it. Stable Diffusion's
maps 512×512×3 to 64×64×4.

**CFG (classifier-free guidance)** — extrapolating between conditional and unconditional
predictions to make the prompt bite harder. The `guidance_scale` dial.

**Checkpoint** — a saved copy of the weights at a step. Not necessarily the best model.

**CLIP** — a model trained to put images and captions in one embedding space. Stable Diffusion
uses its text encoder.

**DreamBooth** — fine-tuning a diffusion model on a small set of images with one fixed caption
and a rare trigger token.

**Epoch** — one pass over the dataset.

**fp16 / bf16** — 16-bit floating point formats. fp16 is faster on a T4; bf16 has more range but
the T4 does not support it well.

**Gradient** — the derivative of the loss with respect to a parameter; the direction to move.

**Latent** — a compressed representation. The 64×64×4 tensor diffusion actually operates on.

**LoRA** — Low-Rank Adaptation. Learns `B·A` instead of a full weight update, where the product
has low rank.

**Loss** — one number measuring how wrong the model is.

**Noise schedule** — how fast the forward process destroys the image.

**Overfitting** — memorising training examples instead of learning the distribution.

**Rank (r)** — the inner dimension of a LoRA update. Capacity, essentially.

**Sampler / scheduler** — the algorithm that turns noise into an image. DDIM, Euler,
DPM-Solver++.

**Seed** — the initial noise tensor. Determines composition.

**SNR** — signal-to-noise ratio. High SNR = clean image, low SNR = static.

**Step** — one parameter update. `max_train_steps` counts these, not images.

**Tensor** — an n-dimensional array. Images, latents and weights are all tensors.

**Trigger token** — the rare string that comes to mean your dataset. Here, `knyface`.

**U-Net** — the denoiser architecture: an encoder, a decoder, and skip connections between them.

**ZeroGPU** — Hugging Face's shared, time-sliced GPU for Spaces.

## B · The command, line by line

| Line | What it does | Change it if… |
|---|---|---|
| `--pretrained_model_name_or_path` | Base model | You want SDXL or SD 2.1 |
| `--instance_data_dir` | The image folder | Never, once you have prepared it |
| `--output_dir` | Where checkpoints go | You want them on a mounted drive |
| `--instance_prompt` | The caption and trigger | You want a different trigger |
| `--resolution` | Training size | You are out of memory (384) |
| `--center_crop` | Crop instead of stretch | Your subjects are full-body |
| `--train_batch_size` | Images per forward pass | You have more than 16 GB |
| `--gradient_accumulation_steps` | Micro-batches per update | You want a larger effective batch |
| `--learning_rate` | Step size | Loss is NaN (lower) or stuck (raise) |
| `--lr_scheduler` | How the rate decays | Rarely |
| `--lr_warmup_steps` | Ramp-up | Rarely |
| `--max_train_steps` | Total updates | Underfitting (up) or overfitting (down) |
| `--checkpointing_steps` | Save interval | You want more candidates |
| `--mixed_precision` | fp16 | Never, on a T4 |
| `--gradient_checkpointing` | Trade speed for memory | You have VRAM to spare |
| `--use_8bit_adam` | Smaller optimiser state | You have VRAM to spare |
| `--rank` | LoRA capacity | Underfitting (up) or memorising (down) |
| `--seed` | Reproducibility | You want a different run |
| `--report_to` | Experiment tracker | You want wandb curves — and `none` is not a valid value any more; `tensorboard` is inert |

## C · Hardware

| GPU | VRAM | SD 1.5 LoRA @384, 450 steps | SDXL LoRA @1024 |
|---|---|---|---|
| T4 | 16 GB | ~25 min | not feasible |
| L4 | 24 GB | ~15 min | ~3 h, tight |
| A10G | 24 GB | ~15 min | ~2.5 h |
| RTX 3090 | 24 GB | ~9 min | ~2 h |
| RTX 4090 | 24 GB | ~6 min | ~1 h |
| A100 40GB | 40 GB | ~5 min | ~40 min |
| M2 Max (MPS) | shared | ~1.5 h | not practical |

Rough figures for 450 steps at 384 px, batch 1 × accumulation 4. Add 30% if you disable
gradient checkpointing; subtract 20% if you raise the batch and use the extra parallelism.

## D · Prompt cookbook

Six prompts that work with this adapter, and why.

```
photo of knyface person, a Kenyan face, studio softbox, neutral grey background, 85mm
```
Studio lighting is over-represented in the dataset, so this is the model's home turf.

```
photo of knyface person, a Kenyan face, soft window light, shallow depth of field, 50mm
```
The most reliable prompt. Diffuse light hides detail the model cannot invent.

```
photo of knyface person, a Kenyan face, outdoor market at dusk, warm practical lights, 35mm
```
Pushes toward context. Backgrounds will be vague; that is the 512 px limit, not a bug.

```
photo of knyface person, a Kenyan face, golden hour backlight, lens flare, 85mm
```
Strong directional light. Good for drama, bad for skin detail.

```
photo of knyface person, a Kenyan face, black and white film portrait, grainy, high contrast
```
Monochrome hides colour errors, which makes it a good diagnostic: if the black-and-white
version looks right and the colour one does not, the problem is colour, not structure.

```
photo of knyface person, a Kenyan face, editorial portrait, muted earth tones, medium format
```
The closest to "professional". Use it when you need something that looks commissioned.

**What not to ask for:** full-body shots, specific named people, text, hands doing something
precise, or anything the dataset never contained. The model cannot invent a concept it has no
evidence for; it will approximate with whatever is nearest, and the approximation will look
wrong.

## E · Further reading

- **Ho, Jain, Abbeel, _Denoising Diffusion Probabilistic Models_ (2020)** — the paper that
  made diffusion work. Read section 2 for the forward process, section 3 for the objective.
- **Song, Meng, Ermon, _Denoising Diffusion Implicit Models_ (2020)** — why you can skip steps.
- **Rombach et al., _High-Resolution Image Synthesis with Latent Diffusion Models_ (2022)** —
  the LDM paper. The architecture behind Stable Diffusion.
- **Radford et al., _Learning Transferable Visual Models From Natural Language Supervision_
  (2021)** — CLIP. Read the contrastive objective section.
- **Hu et al., _LoRA: Low-Rank Adaptation of Large Language Models_ (2021)** — four pages, and
  the entire basis of this book's method.
- **Ruiz et al., _DreamBooth_ (2022)** — fine-tuning with a rare identifier. The recipe's
  ancestor.
- **Vaswani et al., _Attention Is All You Need_ (2017)** — still the clearest explanation of
  attention ever written.
- **Hugging Face `diffusers` documentation** — the DreamBooth example is the reference
  implementation, and its argument list is the ground truth for every flag in this book.

---

*Built as a teaching artefact. The dataset is public; the consent is not implied. If you use
this material, keep the ethics section in it.*
