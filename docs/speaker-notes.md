# Speaker notes — Faces of Kenya

## 01. Faces of Kenya

Welcome. Over the next hour we will go from 'what is a neural network' to a deployed model that generates faces in the style of the dataset. Everything is built to run on a single free Colab T4, so the audience can follow along. The dataset is real: 1,113 images of Kenyan public figures, collected on Hugging Face. The deck is deliberately honest about its limits — small, low-resolution, and not representative of all of Kenya.

## 02. Three things you leave with

Set expectations: the goal is not a state-of-the-art model. It is a complete, reproducible pipeline and the intuition to improve it. The model is small because the constraint is real: 16 GB of VRAM and a free runtime.

## 03. Design is the art of working within limits

The median source image is roughly 239 by 281 pixels. Training at 384 means upscaling. That is a quality ceiling we cannot fully escape; we can only avoid making it worse. The free T4 also disconnects, so checkpoints matter.

## 04. Six acts, one through-line

The through-line is a single question: how does a pile of numbers learn to produce a face? Each act answers one layer of that question. If time is short, Acts 5 and 6 are the practical core; Acts 1 to 4 are the explanation.

## 05. Everything isa tensor

Act one builds the vocabulary. Nothing here is specific to faces or diffusion.

## 06. AI, ML, deep learning — and generative AI

A useful test: if the behaviour was written by a human, it is AI but not necessarily ML. If it emerged from data, it is ML. If it uses a deep network, it is DL. Diffusion models are all four at once.

## 07. Learning is a loop, not a flash of insight

The loss surface has millions of dimensions. We never see it; we only get the local slope. Training is a very high-dimensional walk downhill. Most of the craft is choosing the data, the loss, and the step size.

## 08. A neuron is embarrassingly simple

Emphasise the matrix view: a layer is h = σ(Wx + b), where W is a matrix of weights. A 768-wide layer with 768 inputs has 589,824 weights. GPT-scale models have billions. The arithmetic is trivial; the scale is not.

## 09. An image is a grid of numbers

This is the moment to demystify 'the computer sees a face'. It does not. It sees a tensor. The face is a statistical regularity that the network learns to exploit. Keep the pixel grid and the channel planes on screen while you say this.

## 10. One small filter, slid everywhere

The kernel shown is a hand-designed sharpen filter, used for intuition. In a trained CNN the nine numbers are learned by backprop. Early filters look like edge detectors; later ones look like eyes, noses, fur, and textures.

## 11. Pixels become parts become people

This is the intuition behind transfer learning, which is the entire reason fine-tuning works. We do not teach the model what an edge is. We teach it what a Kenyan face looks like, using features it already has.

## 12. What if an image were a sentence?

This is the bridge to Act 2. Once an image is a sequence of tokens, the same architecture that reads language can read pixels. That unification is one of the big ideas of the last five years.

## 13. Predict the nexttoken

Act two is the conceptual core. If the audience understands attention, everything else follows.

## 14. The task is almost insultingly simple

The 'just next-token prediction' framing is not a dismissal. It is the explanation. Compression and prediction are deeply related: a model that predicts text well has to represent a lot about the world that produced the text.

## 15. Words are not the unit

A fun demonstration: ask a model how many r's are in 'strawberry'. It often fails because it never sees the letters, only the token IDs. This is a tokenisation artefact, not a reasoning failure per se.

## 16. Meaning becomes geometry

Do not overclaim the king/queen analogy — it is a useful intuition, not a law. The important point is that the model learns a continuous space where arithmetic on vectors can correspond to semantic transformations.

## 17. The mechanism that changed everything

Walk the matrix. Row 'it', column 'animal' is 0.62. That means 62 percent of the information 'it' passes forward comes from 'animal'. Nobody programmed that; it fell out of next-token prediction on text.

## 18. Many relationships, in parallel

The block diagram is worth memorising: norm, attention, residual, norm, MLP, residual. Everything else — GPT, BERT, ViT, the text encoder in Stable Diffusion — is a variation on this theme.

## 19. How a probability cloud becomes a sentence

For diffusion the sampler is different — a denoising trajectory rather than a token sequence — but the same idea applies: a distribution is not a decision until you choose a sampling rule. We will return to this in Act 4.

## 20. How a chat model is actually made

Our face LoRA is closest to stage two: a small supervised fine-tune on a narrow dataset. We are not doing preference tuning. But the logic is the same: start from a general model, then specialise with curated examples.

## 21. Borrow a brain.Teach it a face.

Act three is short but crucial. Most beginner failures are data and evaluation failures, not architecture failures.

## 22. What fine-tuning actually does

The phrase 'catastrophic forgetting' sounds dramatic but is literal: fine-tune a model on cats and it may get worse at dogs. LoRA limits the blast radius by leaving the original weights untouched.

## 23. Freeze the model, train a correction

Why low-rank? Because the update needed to adapt a model to a narrow domain tends to live in a much smaller subspace than the full weight matrix. This is an empirical observation that works extremely well in practice.

## 24. Why LoRA is the only sane choice on a T4

If someone asks 'why not SDXL?', the honest answer is time and memory. SDXL LoRA can be made to fit with 8-bit optimisers and aggressive checkpointing, but on a free T4 it is a 6–10 hour run that may disconnect. SD 1.5 is the teaching model.

## 25. Data is the model

This is the slide to linger on. In practice, a careful 800-image dataset beats a scraped 20,000-image dataset. The dataset we use is small and low-resolution; the recipe compensates with curation and realistic expectations.

## 26. Overfitting is memorisation

For diffusion models, loss is a weak proxy for perceptual quality. A model can have low loss and produce plastic-looking faces. Always judge with your eyes on a fixed prompt grid.

## 27. Destroy an image.Learn to reverse it.

Act four is the technical heart of image generation. Take your time with the forward/reverse pair.

## 28. Four ways to make an image

GANs were the quality kings until 2021. Diffusion overtook them because the training signal is stable and the diversity is better. The cost is iterative sampling: you run the network many times per image.

## 29. A controlled destruction

The forward process is the easy half. Because it is fixed, we can generate training pairs for free: take any image, pick a random timestep, add the corresponding noise, and ask the network to recover it.

## 30. Learn to predict the noise

A common misconception: the network does not generate the image in one shot. It makes a small correction, 20 to 1000 times. The scheduler decides how big each correction is.

## 31. The sampler is a dial, not a law

For our recipe: DPM-Solver++ with 28 steps, guidance 6.5. That is a good default. If you need speed, drop to 20 steps; if you need a specific look, try Euler ancestral.

## 32. Don't paint in pixels

This is the single most important architectural idea in Stable Diffusion. Running diffusion in pixel space at 512 would be prohibitively slow. The VAE makes it affordable. It also explains why VAE artefacts (softness, colour shifts) show up in the final image.

## 33. Cross-attention is the steering wheel

The 77-token limit is why long, clause-heavy prompts get truncated. Put the important words first. The negative prompt is encoded the same way and used to push the prediction away from those concepts.

## 34. Turn the prompt up — carefully

If faces look plastic and over-contrasted, the first thing to check is guidance, not the LoRA. Drop from 7.5 to 6 and compare. The second thing is the VAE and the number of steps.

## 35. The model landscape, by T4 feasibility

The honest advice: learn on SD 1.5, then move to SDXL when you have an A100 or a Modal budget. The concepts transfer one-to-one. The command changes; the recipe does not.

## 36. 1,113 faces.One T4.

Act five is the recipe. Everything before this was scaffolding for these slides.

## 37. 1,113 faces, honestly described

Be explicit about the limitations. The dataset is a convenience sample of public figures. It is not a representative sample of Kenya's 50-plus communities. The images are small. And the dataset card has no licence, which matters for anything beyond a personal demo.

## 38. Twenty minutes here saves three hours

The dataset already has train/validation/test splits, so use them. But note that the splits are random by image, not by identity. A stricter evaluation holds out entire people.

## 39. Square, 384, consistent

If your sources are below 300 px, Real-ESRGAN 2× before cropping gives the model more high-frequency detail to learn. It is hallucinated detail, but it is better than blur. Be honest about that trade-off.

## 40. One rare token to bind them

DreamBooth's single-prompt mode is the simplest path. It works well for a domain LoRA. The limitation: everything in the prompt gets bound to the token, including the lighting and composition. Per-image captions fix that, at the cost of more preparation.

## 41. The exact run, from a clean Colab

The training script is a single file. You do not need to clone the repo or install it — you need the five packages it imports and the file itself, pinned to the same tag as your diffusers version. If you use a newer tag, check the argument names: they do change. The pins are exact, including torchao's floor, because an unpinned install is how the last run died. The one flag that will bite you is --report_to=none, which every older tutorial shows: accelerate 1.x no longer accepts "none" and dies at startup with 'Unsupported logging capability'. Leave the flag out instead.

## 42. Every dial, and why it is set there

If you change one thing, change steps. 1000 is conservative, 2000 is risky on this dataset. Checkpoint every 300 and pick with your eyes. The learning rate is the second most sensitive.

## 43. OOM is a budget problem, not a failure

On Colab, 'Runtime → Disconnect and delete runtime' is not a joke. A stale notebook can hold GPU memory. Also check that you are actually on a T4 and not a CPU runtime.

## 44. Watch the samples, not the loss

The validation prompt should include the trigger and vary the rest: 'photo of knyface person, studio light', '... outdoor, golden hour', '... black and white'. If all four look identical, you have overfit.

## 45. Six ways it goes wrong — and the fix

A useful debugging order: data first, then guidance, then steps, then rank, then learning rate. Beginners tend to change the learning rate first; it is usually the last thing that matters.

## 46. The prompt recipe

The 50mm and shallow depth of field are not magic — they are dataset statistics. If your dataset is studio headshots, ask for studio headshots. Prompt in the direction the data actually points.

## 47. A model in a folderis a hobby.

Act six turns the artefact into something another person can use.

## 48. Host the weights where people already look

The model card is not paperwork. It is the interface: base model, trigger word, intended use, limitations, licence. A model without a card is a binary blob. The HF widget will not run a LoRA by itself, so link to the Space for a live demo.

## 49. A demo in forty lines

ZeroGPU is shared, so the queue is real. Set duration to 60 seconds and keep the resolution at 512. For a private or high-traffic demo, Modal is the better tool.

## 50. Serverless GPUs, one decorator away

Modal's pitch is simple: write Python, get a container with a GPU, pay per second. The volume is the key detail — without it, every cold start re-downloads the base model.

## 51. The same model, two front doors

The UI itself is deliberately boring: prompt, negative prompt, steps, guidance, seed, a 2×2 gallery. Boring is good. The interesting part is the model, not the interface.

## 52. What is in the box

The notebook is the primary path for beginners. The scripts are the same logic, factored for reuse. The Modal app imports the shared UI so there is one interface to maintain.

## 53. A face is not a style

This is not legal advice. It is a checklist for a responsible builder. The dataset is a convenience sample of public figures; public availability is not the same as consent to be turned into a generative model. If you publish the weights, publish the limitations too.

## 54. Four ways to take this further

The most valuable upgrade is data, not architecture. A consented, high-resolution, diverse dataset will improve results more than swapping SD 1.5 for SDXL.

## 55. The model does not know what a face is.It knows what your data looks like.

Close on this. It reframes the whole talk: the model is a mirror of the dataset, including its biases and its gaps. That is both the opportunity and the responsibility.

## 56. Asante.

Thank the audience. Point them at the notebook first, the handbook second.
