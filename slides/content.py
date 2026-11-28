"""The deck, as data. One source of truth for the PDF, the PPTX and the speaker notes."""
from __future__ import annotations

TITLE = "Faces of Kenya"
SUBTITLE = "Fine-tuning a text-to-image model to generate realistic Kenyan faces — on one free T4."

SLIDES = [
    # ------------------------------------------------------------------ 01
    dict(
        layout="cover",
        eyebrow="A practical field guide · 2026",
        title=["Faces", "of <em>Kenya</em>"],
        subtitle=SUBTITLE,
        meta=[
            ("Dataset", "lyle-mlengineer/kenyan-celeb-faces"),
            ("Base model", "Stable Diffusion 1.5"),
            ("Adapter", "LoRA · rank 16"),
            ("Runtime", "≈ 25 minutes on a T4"),
        ],
        images=[
            "../assets/dataset/sample-00.jpg",
            "../assets/dataset/sample-02.jpg",
            "../assets/dataset/sample-04.jpg",
            "../assets/dataset/sample-06.jpg",
            "../assets/dataset/sample-08.jpg",
            "../assets/dataset/sample-10.jpg",
        ],
        notes=(
            "Welcome. Over the next hour we will go from 'what is a neural network' to a deployed "
            "model that generates faces in the style of the dataset. Everything is built to run on a "
            "single free Colab T4, so the audience can follow along. The dataset is real: 1,113 images "
            "of Kenyan public figures, collected on Hugging Face. The deck is deliberately honest about "
            "its limits — small, low-resolution, and not representative of all of Kenya."
        ),
    ),
    # ------------------------------------------------------------------ 02
    dict(
        layout="cards",
        kicker="The promise",
        title="Three things you leave with",
        deck="Not a certificate. Artefacts you can open, run, and show someone.",
        cols=3,
        bigidea="One GPU. One dataset. <em>One afternoon.</em>",
        cards=[
            ("01", "A model you trained", "A 14 MB LoRA adapter that turns Stable Diffusion into a Kenyan face generator. Yours, on your own Hugging Face account."),
            ("02", "A demo you can share", "The same model behind a Gradio UI in Colab, a Hugging Face Space, and a Modal serverless endpoint."),
            ("03", "A mental model", "Tokens, embeddings, attention, diffusion, fine-tuning — enough to read the papers without fear."),
        ],
        notes=(
            "Set expectations: the goal is not a state-of-the-art model. It is a complete, reproducible "
            "pipeline and the intuition to improve it. The model is small because the constraint is real: "
            "16 GB of VRAM and a free runtime."
        ),
    ),
    # ------------------------------------------------------------------ 03
    dict(
        layout="stats",
        kicker="The constraint",
        title="Design is the art of working within limits",
        deck="A T4 is not a data centre. That single fact shapes every choice that follows.",
        stats=[
            ("1", "GPU", "Tesla T4 · 16 GB", "free Colab tier"),
            ("1,113", "images", "889 train · 107 val · 117 test", "≈ 84 MB total"),
            ("240", "px median", "short side of the source images", "we will upscale to 384"),
            ("0", "cloud bill", "if you stop the runtime", "≈ 25 min per run"),
        ],
        notes=(
            "The median source image is roughly 239 by 281 pixels. Training at 384 means upscaling. "
            "That is a quality ceiling we cannot fully escape; we can only avoid making it worse. "
            "The free T4 also disconnects, so checkpoints matter."
        ),
    ),
    # ------------------------------------------------------------------ 04
    dict(
        layout="pipeline",
        kicker="Roadmap",
        title="Six acts, one through-line",
        deck="Foundations → language models → fine-tuning → diffusion → the recipe → shipping.",
        steps=[
            ("01", "Foundations", "AI, ML, computer vision, CNNs and ViTs. 10 min."),
            ("02", "Transformers", "Tokens, embeddings, attention, sampling. 12 min."),
            ("03", "Fine-tuning", "Full vs LoRA, data, overfitting. 8 min."),
            ("04", "Diffusion", "Noising, denoising, latents, guidance. 15 min."),
            ("05", "The recipe", "Dataset, captions, command, failure modes. 12 min."),
            ("06", "Ship it", "Hugging Face, Colab UI, Modal, ethics. 10 min."),
        ],
        notes=(
            "The through-line is a single question: how does a pile of numbers learn to produce a face? "
            "Each act answers one layer of that question. If time is short, Acts 5 and 6 are the practical "
            "core; Acts 1 to 4 are the explanation."
        ),
    ),
    # ------------------------------------------------------------------ 05
    dict(
        layout="section",
        num="01",
        kicker="Act one",
        title="Everything is<br><em>a tensor</em>",
        blurb="Before faces, before diffusion, there is a function with adjustable numbers. Learning is how those numbers move.",
        points=[
            ("AI / ML / DL", "The nesting dolls of the field."),
            ("The loop", "Predict, measure, blame, adjust."),
            ("Vision", "Pixels, convolution, and the ViT."),
        ],
        notes="Act one builds the vocabulary. Nothing here is specific to faces or diffusion.",
    ),
    # ------------------------------------------------------------------ 06
    dict(
        layout="twocol",
        kicker="Definitions",
        title="AI, ML, deep learning — and generative AI",
        deck="The words are nested, not interchangeable. Precision here saves confusion later.",
        bullets=[
            ("Artificial intelligence", "any system that performs tasks we associate with intelligence. A rule-based chatbot from 1966 counts."),
            ("Machine learning", "systems that improve at a task by fitting patterns in data instead of following hand-written rules."),
            ("Deep learning", "machine learning with many-layer neural networks. The 'deep' is literal: stacked layers of weights."),
            ("Generative AI", "models that learn a probability distribution over data and can sample new examples from it."),
        ],
        figure="venn",
        figcap="<b>Figure 1.</b> Generative AI is a small, recent island inside a much older archipelago.",
        notes=(
            "A useful test: if the behaviour was written by a human, it is AI but not necessarily ML. "
            "If it emerged from data, it is ML. If it uses a deep network, it is DL. Diffusion models "
            "are all four at once."
        ),
    ),
    # ------------------------------------------------------------------ 07
    dict(
        layout="twocol",
        kicker="The learning loop",
        title="Learning is a loop, not a flash of insight",
        deck="Every model in this deck — a face generator, a chatbot — is trained by the same four-step cycle.",
        bullets=[
            ("Predict", "push a batch of examples through the model and get an output."),
            ("Measure", "compare the output to the truth with a loss function. One number."),
            ("Blame", "backpropagation computes how much each weight contributed to that number."),
            ("Adjust", "the optimiser takes a small step downhill: θ ← θ − η∇L(θ)."),
        ],
        figure="loop",
        figcap="<b>Figure 2.</b> The gradient is the slope of the loss surface. η is the learning rate.",
        notes=(
            "The loss surface has millions of dimensions. We never see it; we only get the local slope. "
            "Training is a very high-dimensional walk downhill. Most of the craft is choosing the data, "
            "the loss, and the step size."
        ),
    ),
    # ------------------------------------------------------------------ 08
    dict(
        layout="twocol",
        kicker="The atom",
        title="A neuron is embarrassingly simple",
        deck="Multiply inputs by weights, add a bias, squash through a nonlinearity. That is the whole unit.",
        bullets=[
            ("Weights", "learned importance. Training changes them; inference does not."),
            ("Bias", "a learned threshold that shifts the neuron's activation."),
            ("Nonlinearity", "without it, stacked layers collapse into one linear map. ReLU and GELU are the common choices."),
            ("Depth", "a 'deep' network is just this unit, vectorised into matrices, stacked dozens of times."),
        ],
        figure="neuron",
        figcap="<b>Figure 3.</b> A single neuron can only draw a line. A network can draw a face.",
        notes=(
            "Emphasise the matrix view: a layer is h = σ(Wx + b), where W is a matrix of weights. "
            "A 768-wide layer with 768 inputs has 589,824 weights. GPT-scale models have billions. "
            "The arithmetic is trivial; the scale is not."
        ),
    ),
    # ------------------------------------------------------------------ 09
    dict(
        layout="twocol",
        kicker="Computer vision",
        title="An image is a grid of numbers",
        deck="A 512 × 512 colour image is 786,432 numbers. A face is a pattern in that grid.",
        bullets=[
            ("Shape", "height × width × channels. RGB gives three channels; a batch adds a fourth dimension."),
            ("Range", "stored as 0–255 integers, normalised to [−1, 1] or [0, 1] before the network sees them."),
            ("No meaning", "the number 214 is not 'skin'. Meaning is constructed by the layers, not stored in the pixel."),
            ("Resolution", "more pixels means more detail — and quadratically more compute for attention."),
        ],
        figure="tensor",
        figcap="<b>Figure 4.</b> A crop is just a small matrix. A dataset is a stack of matrices.",
        notes=(
            "This is the moment to demystify 'the computer sees a face'. It does not. It sees a tensor. "
            "The face is a statistical regularity that the network learns to exploit. Keep the pixel grid "
            "and the channel planes on screen while you say this."
        ),
    ),
    # ------------------------------------------------------------------ 10
    dict(
        layout="twocol",
        kicker="The convolution",
        title="One small filter, slid everywhere",
        deck="A convolution is a 3 × 3 (or 7 × 7) window of weights that scans the image and produces a feature map.",
        bullets=[
            ("Weight sharing", "the same nine weights are reused at every position. That is why CNNs are cheap."),
            ("Translation invariance", "a face in the corner activates the same filter as a face in the centre."),
            ("Hierarchy", "stack convolutions and the receptive field grows: edges → textures → parts."),
            ("Cost", "output size is (W − K + 2P) / S + 1. Padding keeps the map from shrinking."),
        ],
        figure="conv",
        figcap="<b>Figure 5.</b> A sharpening kernel. Learned kernels detect whatever helps the loss.",
        notes=(
            "The kernel shown is a hand-designed sharpen filter, used for intuition. In a trained CNN the "
            "nine numbers are learned by backprop. Early filters look like edge detectors; later ones look "
            "like eyes, noses, fur, and textures."
        ),
    ),
    # ------------------------------------------------------------------ 11
    dict(
        layout="twocol",
        kicker="The hierarchy",
        title="Pixels become parts become people",
        deck="Depth is what turns a pile of edges into a representation of a face.",
        bullets=[
            ("Layer 1–2", "oriented edges, colour blobs, simple gradients."),
            ("Layer 3–4", "textures, corners, curves, repeating motifs."),
            ("Layer 5+", "object parts: an eye, a nose, a jawline, a hairstyle."),
            ("Why it matters", "these features transfer. A network trained on ImageNet already knows what an edge is."),
        ],
        figure="cnn",
        figcap="<b>Figure 6.</b> The receptive field of a deep neuron can cover the whole face.",
        notes=(
            "This is the intuition behind transfer learning, which is the entire reason fine-tuning works. "
            "We do not teach the model what an edge is. We teach it what a Kenyan face looks like, using "
            "features it already has."
        ),
    ),
    # ------------------------------------------------------------------ 12
    dict(
        layout="twocol",
        kicker="Vision transformers",
        title="What if an image were a sentence?",
        deck="Cut the image into patches, treat each patch as a token, and let self-attention do the rest.",
        bullets=[
            ("Patchify", "a 224 × 224 image becomes 196 patches of 16 × 16 pixels."),
            ("Project", "each patch is flattened and linearly projected into the model dimension."),
            ("Attend", "every patch can attend to every other patch from the first layer. Global from the start."),
            ("Trade-off", "attention is O(n²) in patches, and ViTs need more data than CNNs to train from scratch."),
        ],
        figure="vit",
        figcap="<b>Figure 7.</b> A ViT is a transformer that happens to eat patches instead of words.",
        notes=(
            "This is the bridge to Act 2. Once an image is a sequence of tokens, the same architecture that "
            "reads language can read pixels. That unification is one of the big ideas of the last five years."
        ),
    ),
    # ------------------------------------------------------------------ 13
    dict(
        layout="section",
        num="02",
        kicker="Act two",
        title="Predict the next<br><em>token</em>",
        blurb="A language model is an autocomplete engine at enormous scale. Tokens, embeddings, attention, sampling — that is the whole machine.",
        points=[
            ("Tokenisation", "Words are not the unit. Subwords are."),
            ("Attention", "The mechanism that lets context flow."),
            ("Sampling", "How a distribution becomes a sentence."),
        ],
        notes="Act two is the conceptual core. If the audience understands attention, everything else follows.",
    ),
    # ------------------------------------------------------------------ 14
    dict(
        layout="twocol",
        kicker="Language modelling",
        title="The task is almost insultingly simple",
        deck="Given a sequence of tokens, predict a probability for every possible next token.",
        bullets=[
            ("Training", "show the model real text, mask the next token, measure cross-entropy, backpropagate."),
            ("Scale", "the same objective, on trillions of tokens, produces translation, code, and reasoning-like behaviour."),
            ("Autoregressive", "generate one token, append it, repeat. The model conditions on its own output."),
            ("Why it works", "to predict text well you must internalise grammar, facts, style, and some logic."),
        ],
        figure="nexttoken",
        figcap="<b>Figure 8.</b> A distribution over the vocabulary, produced at every position.",
        notes=(
            "The 'just next-token prediction' framing is not a dismissal. It is the explanation. "
            "Compression and prediction are deeply related: a model that predicts text well has to represent "
            "a lot about the world that produced the text."
        ),
    ),
    # ------------------------------------------------------------------ 15
    dict(
        layout="twocol",
        kicker="Tokenisation",
        title="Words are not the unit",
        deck="Models do not see letters or words. They see integer IDs from a fixed vocabulary.",
        bullets=[
            ("Byte-pair encoding", "start with bytes, repeatedly merge the most frequent adjacent pair. Frequent words become one token."),
            ("Subwords", "'unbelievable' becomes un + believ + able. Rare names get split; common words do not."),
            ("Vocabulary", "GPT-2: 50,257. BERT: 30,522. LLaMA 3: 128,256. Bigger vocab, shorter sequences."),
            ("Consequences", "context limits, API pricing, and tokenisation artefacts (why models struggle to count letters) all start here."),
        ],
        figure="bpe",
        figcap="<b>Figure 9.</b> The vocabulary is learned from data, not designed by hand.",
        notes=(
            "A fun demonstration: ask a model how many r's are in 'strawberry'. It often fails because it "
            "never sees the letters, only the token IDs. This is a tokenisation artefact, not a reasoning "
            "failure per se."
        ),
    ),
    # ------------------------------------------------------------------ 16
    dict(
        layout="twocol",
        kicker="Embeddings",
        title="Meaning becomes geometry",
        deck="Each token ID indexes a learned vector. Similar meanings end up close together.",
        bullets=[
            ("Lookup", "an embedding matrix of shape [vocabulary × d_model]. 50,257 × 768 is 38 million numbers."),
            ("Geometry", "distance encodes similarity; direction encodes relationships. The famous king − man + woman ≈ queen."),
            ("Context", "these are static token vectors. Attention later mixes them into context-specific representations."),
            ("Position", "order is injected by adding positional information — sinusoidal, learned, or RoPE."),
        ],
        figure="embedding",
        figcap="<b>Figure 10.</b> A 2-D sketch. Real embeddings live in 768 to 12,288 dimensions.",
        notes=(
            "Do not overclaim the king/queen analogy — it is a useful intuition, not a law. The important "
            "point is that the model learns a continuous space where arithmetic on vectors can correspond "
            "to semantic transformations."
        ),
    ),
    # ------------------------------------------------------------------ 17
    dict(
        layout="twocol",
        kicker="Attention",
        title="The mechanism that changed everything",
        deck="Every token asks a question, every token advertises an answer, and the answers are mixed by relevance.",
        bullets=[
            ("Query", "what this token is looking for, projected from its embedding."),
            ("Key", "what every token offers, also projected. The dot product QKᵀ scores the match."),
            ("Value", "the content that gets passed along, weighted by the softmax scores."),
            ("Formula", "Attention(Q, K, V) = softmax(QKᵀ / √dₖ) V. The √dₖ keeps the scores from exploding."),
        ],
        figure="attention",
        figcap="<b>Figure 11.</b> In 'because it was tired', 'it' attends to 'animal' — learned coreference.",
        notes=(
            "Walk the matrix. Row 'it', column 'animal' is 0.62. That means 62 percent of the information "
            "'it' passes forward comes from 'animal'. Nobody programmed that; it fell out of next-token "
            "prediction on text."
        ),
    ),
    # ------------------------------------------------------------------ 18
    dict(
        layout="twocol",
        kicker="Multi-head attention",
        title="Many relationships, in parallel",
        deck="One attention pattern is not enough. Heads specialise: syntax, coreference, position, punctuation.",
        bullets=[
            ("Heads", "8 to 128 parallel attention operations, each with its own Q, K, V projections."),
            ("Concat", "the heads are concatenated and mixed by an output projection W_O."),
            ("Causal mask", "in a decoder, token t may only attend to tokens ≤ t. That is what makes generation possible."),
            ("Cost", "O(n²) in sequence length. This is why context windows are expensive, and why KV caching exists."),
        ],
        figure="block",
        figcap="<b>Figure 12.</b> The transformer block. Residuals are the gradient highway that makes depth trainable.",
        notes=(
            "The block diagram is worth memorising: norm, attention, residual, norm, MLP, residual. "
            "Everything else — GPT, BERT, ViT, the text encoder in Stable Diffusion — is a variation on "
            "this theme."
        ),
    ),
    # ------------------------------------------------------------------ 19
    dict(
        layout="twocol",
        kicker="Sampling",
        title="How a probability cloud becomes a sentence",
        deck="The model outputs logits. Sampling turns those numbers into one chosen token.",
        bullets=[
            ("Temperature", "divide logits by T before softmax. T < 1 sharpens, T > 1 flattens."),
            ("Top-k", "keep the k highest-probability tokens, renormalise, sample."),
            ("Top-p", "keep the smallest set of tokens whose cumulative probability exceeds p. Adaptive."),
            ("Greedy", "always take the argmax. Deterministic, often repetitive. Good for code, dull for prose."),
        ],
        figure="sampling",
        figcap="<b>Figure 13.</b> Same model, different personality. Temperature is a creativity dial, not a quality dial.",
        notes=(
            "For diffusion the sampler is different — a denoising trajectory rather than a token sequence — "
            "but the same idea applies: a distribution is not a decision until you choose a sampling rule. "
            "We will return to this in Act 4."
        ),
    ),
    # ------------------------------------------------------------------ 20
    dict(
        layout="pipeline",
        kicker="The full recipe",
        title="How a chat model is actually made",
        deck="Fine-tuning is one stage in a longer pipeline. Understanding the stages tells you what fine-tuning can and cannot fix.",
        steps=[
            ("01", "Pretrain", "Next-token prediction on trillions of tokens. Expensive, general, raw."),
            ("02", "Supervised fine-tune", "Instruction/answer pairs. Teaches format and helpfulness."),
            ("03", "Preference tuning", "Humans rank outputs; RLHF or DPO aligns the model with preferences."),
            ("04", "Serve", "Quantise, cache, add tools, guardrails, and evaluation."),
        ],
        notes=(
            "Our face LoRA is closest to stage two: a small supervised fine-tune on a narrow dataset. "
            "We are not doing preference tuning. But the logic is the same: start from a general model, "
            "then specialise with curated examples."
        ),
    ),
    # ------------------------------------------------------------------ 21
    dict(
        layout="section",
        num="03",
        kicker="Act three",
        title="Borrow a brain.<br><em>Teach it a face.</em>",
        blurb="Fine-tuning is not training from scratch. It is a small, deliberate nudge to a model that already understands images.",
        points=[
            ("Full vs LoRA", "All the weights, or a tiny correction."),
            ("Data", "Quality, diversity, and consent beat volume."),
            ("Overfitting", "When the model memorises instead of learning."),
        ],
        notes="Act three is short but crucial. Most beginner failures are data and evaluation failures, not architecture failures.",
    ),
    # ------------------------------------------------------------------ 22
    dict(
        layout="twocol",
        kicker="Definition",
        title="What fine-tuning actually does",
        deck="Continue training a pretrained model on a narrow dataset so its weights move toward your distribution.",
        bullets=[
            ("Full fine-tuning", "update every weight. Powerful, expensive, and prone to catastrophic forgetting."),
            ("Parameter-efficient", "freeze the base model and train a small set of new parameters. LoRA is the workhorse."),
            ("The nudge", "you are not teaching the model to see. You are teaching it your faces, your style, your prompt language."),
            ("Forgetting", "a narrow dataset can erase general ability. Keeping the base frozen is insurance."),
        ],
        figure="finetune",
        figcap="<b>Figure 14.</b> Full fine-tuning moves everything. LoRA moves a small, reversible correction.",
        notes=(
            "The phrase 'catastrophic forgetting' sounds dramatic but is literal: fine-tune a model on "
            "cats and it may get worse at dogs. LoRA limits the blast radius by leaving the original "
            "weights untouched."
        ),
    ),
    # ------------------------------------------------------------------ 23
    dict(
        layout="twocol",
        kicker="LoRA",
        title="Freeze the model, train a correction",
        deck="A big weight matrix is approximately low-rank. So represent the update as the product of two thin matrices.",
        bullets=[
            ("The maths", "W′ = W + (α/r) · B A. A is r × k, B is d × r, and B starts at zero."),
            ("Parameters", "r(d + k) instead of d × k. At r = 16 that is a rounding error next to the base model."),
            ("Alpha", "α/r scales the update. α = r means a scale of 1.0, the usual starting point."),
            ("Portability", "the adapter is a separate 14 MB file. Load it, unload it, stack it, share it."),
        ],
        figure="lora",
        figcap="<b>Figure 15.</b> The base model is read-only. Only A and B receive gradients.",
        notes=(
            "Why low-rank? Because the update needed to adapt a model to a narrow domain tends to live in a "
            "much smaller subspace than the full weight matrix. This is an empirical observation that works "
            "extremely well in practice."
        ),
    ),
    # ------------------------------------------------------------------ 24
    dict(
        layout="table",
        kicker="Feasibility",
        title="Why LoRA is the only sane choice on a T4",
        deck="The T4 has 16 GB. The question is not 'what is best?' but 'what fits and finishes?'.",
        headers=["Approach", "Peak VRAM", "Time on T4", "Verdict"],
        rows=[
            ["SD 1.5 + LoRA (r = 16)", "8–10 GB", "1.5–3 h", '<span class="ok">✓ this guide</span>'],
            ["SD 1.5 full fine-tune", "20–24 GB", "—", '<span class="no">✗ out of memory</span>'],
            ["SDXL + LoRA (1024 px)", "16–20 GB", "6–10 h", '<span class="mid">⚠ tight, slow</span>'],
            ["FLUX.1 + LoRA", "40 GB+", "—", '<span class="no">✗ needs an A100</span>'],
        ],
        note="Approximate, batch 1, fp16, gradient checkpointing. Your mileage will vary with driver and Colab version.",
        bigidea="The T4 is the budget. <em>LoRA is how you stay inside it.</em>",
        notes=(
            "If someone asks 'why not SDXL?', the honest answer is time and memory. SDXL LoRA can be made to "
            "fit with 8-bit optimisers and aggressive checkpointing, but on a free T4 it is a 6–10 hour run "
            "that may disconnect. SD 1.5 is the teaching model."
        ),
    ),
    # ------------------------------------------------------------------ 25
    dict(
        layout="cards",
        kicker="Data",
        title="Data is the model",
        deck="A generative model can only be as good as the distribution you show it. Six things matter more than architecture.",
        cols=3,
        bigidea="A careful 800 beats a scraped 20,000.",
        cards=[
            ("01", "Quality", "Sharp, well-lit, unobstructed faces. One blurry image teaches blur."),
            ("02", "Diversity", "Poses, ages, skin tones, lighting, attire, backgrounds. A narrow set produces a narrow model."),
            ("03", "Captions", "Describe what varies, not what is constant. The trigger token carries the identity."),
            ("04", "Duplicates", "Near-duplicates silently upweight one face. Deduplicate before training."),
            ("05", "Consent", "A face is personal data. Document permission and the licence of every image."),
            ("06", "Resolution", "Below ~256 px, the model learns softness. Upscale or exclude."),
        ],
        notes=(
            "This is the slide to linger on. In practice, a careful 800-image dataset beats a scraped "
            "20,000-image dataset. The dataset we use is small and low-resolution; the recipe compensates "
            "with curation and realistic expectations."
        ),
    ),
    # ------------------------------------------------------------------ 26
    dict(
        layout="twocol",
        kicker="Evaluation",
        title="Overfitting is memorisation",
        deck="A generative model can look great on training data and be useless on a new prompt.",
        bullets=[
            ("Train loss", "falls monotonically. It is a measure of fit, not of quality."),
            ("Validation loss", "falls, bottoms out, then rises. The turning point is where memorisation begins."),
            ("Sample grids", "the real test. Generate the same four prompts at every checkpoint and compare."),
            ("Holdout identities", "keep 10% of the dataset out. If the model reproduces them, it memorised."),
        ],
        figure="loss",
        figcap="<b>Figure 16.</b> Early stopping is a data decision disguised as a hyperparameter.",
        notes=(
            "For diffusion models, loss is a weak proxy for perceptual quality. A model can have low loss and "
            "produce plastic-looking faces. Always judge with your eyes on a fixed prompt grid."
        ),
    ),
    # ------------------------------------------------------------------ 27
    dict(
        layout="section",
        num="04",
        kicker="Act four",
        title="Destroy an image.<br><em>Learn to reverse it.</em>",
        blurb="Diffusion models are trained on a single, almost absurd task: given a noisy image, predict the noise that was added.",
        points=[
            ("Forward", "A fixed recipe turns data into noise."),
            ("Reverse", "A network learns to undo one step."),
            ("Latent", "Do it in a compressed space, not in pixels."),
        ],
        notes="Act four is the technical heart of image generation. Take your time with the forward/reverse pair.",
    ),
    # ------------------------------------------------------------------ 28
    dict(
        layout="table",
        kicker="Generative families",
        title="Four ways to make an image",
        deck="Diffusion did not invent image generation. It won a specific trade-off between quality, diversity, and trainability.",
        headers=["Family", "Idea", "Strength", "Weakness"],
        rows=[
            ["GAN", "Generator vs discriminator, adversarial game", "fast, sharp", "unstable, mode collapse"],
            ["VAE", "Compress to a latent, decode", "principled, fast", "blurry samples"],
            ["Diffusion", "Learn to reverse gradual noising", "quality + diversity", "slow sampling"],
            ["Autoregressive", "Predict image tokens in sequence", "simple objective", "expensive, coarse"],
        ],
        note="Stable Diffusion is a latent diffusion model: a VAE plus a diffusion model in the latent space.",
        bigidea="Quality and diversity, finally on speaking terms.",
        notes=(
            "GANs were the quality kings until 2021. Diffusion overtook them because the training signal is "
            "stable and the diversity is better. The cost is iterative sampling: you run the network many "
            "times per image."
        ),
    ),
    # ------------------------------------------------------------------ 29
    dict(
        layout="twocol",
        kicker="Forward process",
        title="A controlled destruction",
        deck="Add a little Gaussian noise, over and over, until the image is indistinguishable from static.",
        bullets=[
            ("Fixed, not learned", "the forward process has no parameters. It is a schedule, not a network."),
            ("Closed form", "x_t = √ᾱ_t · x₀ + √(1 − ᾱ_t) · ε. Jump to any timestep in one line."),
            ("Schedule", "linear, cosine, or sigmoid. Cosine preserves signal longer, which helps detail."),
            ("Endpoint", "at t = T, ᾱ_T ≈ 0 and x_T is pure Gaussian noise."),
        ],
        figure="forward",
        figcap="<b>Figure 17.</b> The same face at t = 0, 250, 500, 750, 1000. The information is destroyed, not moved.",
        notes=(
            "The forward process is the easy half. Because it is fixed, we can generate training pairs for "
            "free: take any image, pick a random timestep, add the corresponding noise, and ask the network "
            "to recover it."
        ),
    ),
    # ------------------------------------------------------------------ 30
    dict(
        layout="twocol",
        kicker="Reverse process",
        title="Learn to predict the noise",
        deck="The network sees a noisy latent, the timestep, and the text. It predicts the noise that was added.",
        bullets=[
            ("U-Net", "a convolutional encoder–decoder with skip connections and attention at several resolutions."),
            ("Conditioning", "the timestep is embedded and injected; the prompt enters through cross-attention."),
            ("Loss", "L = E‖ε − ε_θ(x_t, t, c)‖². Predict the noise, subtract a little, repeat."),
            ("Why it works", "denoising is a hard but well-posed task. The model never has to imagine the whole image at once."),
        ],
        figure="reverse",
        figcap="<b>Figure 18.</b> One network, reused at every step. Sampling is a loop, not a single forward pass.",
        notes=(
            "A common misconception: the network does not generate the image in one shot. It makes a small "
            "correction, 20 to 1000 times. The scheduler decides how big each correction is."
        ),
    ),
    # ------------------------------------------------------------------ 31
    dict(
        layout="twocol",
        kicker="Samplers",
        title="The sampler is a dial, not a law",
        deck="The same trained model can be sampled with different numerical schemes. Speed and character change; the weights do not.",
        bullets=[
            ("DDPM", "the original stochastic sampler. 1000 steps, high quality, slow."),
            ("DDIM", "deterministic, 20–50 steps. The default workhorse for a long time."),
            ("DPM-Solver++", "15–25 steps. Often the best quality-per-step in diffusers."),
            ("Euler / ancestral", "simple, fast, slightly different texture. Great for iteration."),
        ],
        figure="schedule",
        figcap="<b>Figure 19.</b> The noise schedule defines how much signal survives at each timestep.",
        notes=(
            "For our recipe: DPM-Solver++ with 28 steps, guidance 6.5. That is a good default. If you need "
            "speed, drop to 20 steps; if you need a specific look, try Euler ancestral."
        ),
    ),
    # ------------------------------------------------------------------ 32
    dict(
        layout="twocol",
        kicker="Latent diffusion",
        title="Don't paint in pixels",
        deck="A 512 × 512 image is 786,432 values. The same image is 16,384 values in a compressed latent.",
        bullets=[
            ("VAE", "an autoencoder trained to compress and reconstruct. 8× spatial downsample, 4 channels."),
            ("Latent", "64 × 64 × 4 for a 512 × 512 image. Diffusion runs here, 48× cheaper."),
            ("U-Net", "the denoiser. In SD 1.5 it is about 860 million parameters."),
            ("Text encoder", "CLIP ViT-L/14, about 123 million parameters, frozen during LoRA training."),
        ],
        figure="latent",
        figcap="<b>Figure 20.</b> The VAE is a compression codec. The U-Net is the artist. The text encoder is the brief.",
        notes=(
            "This is the single most important architectural idea in Stable Diffusion. Running diffusion in "
            "pixel space at 512 would be prohibitively slow. The VAE makes it affordable. It also explains "
            "why VAE artefacts (softness, colour shifts) show up in the final image."
        ),
    ),
    # ------------------------------------------------------------------ 33
    dict(
        layout="twocol",
        kicker="Conditioning",
        title="Cross-attention is the steering wheel",
        deck="Your prompt becomes a sequence of 77 embeddings. Every denoising step reads them again.",
        bullets=[
            ("Tokenise", "CLIP's tokenizer, 77 tokens including start and end. Longer prompts are truncated."),
            ("Encode", "a frozen text transformer turns tokens into 768-dimensional context vectors."),
            ("Cross-attend", "the latent's queries attend to the text's keys and values at each U-Net level."),
            ("Implication", "prompt order matters; early tokens carry more weight; negatives are just another prompt."),
        ],
        figure="crossattn",
        figcap="<b>Figure 21.</b> Text supplies keys and values. The latent supplies the queries.",
        notes=(
            "The 77-token limit is why long, clause-heavy prompts get truncated. Put the important words "
            "first. The negative prompt is encoded the same way and used to push the prediction away from "
            "those concepts."
        ),
    ),
    # ------------------------------------------------------------------ 34
    dict(
        layout="twocol",
        kicker="Guidance",
        title="Turn the prompt up — carefully",
        deck="Classifier-free guidance runs the model twice and extrapolates away from the unconditional prediction.",
        bullets=[
            ("The formula", "ε̂ = ε_uncond + s · (ε_cond − ε_uncond). s = 1 means no guidance."),
            ("Low s", "more diversity, looser adherence, sometimes dreamier."),
            ("High s", "stronger prompt adherence, then over-saturation, burnt contrast, and brittle anatomy."),
            ("Sweet spot", "6–8 for SD 1.5. Change one dial at a time."),
        ],
        figure="cfg",
        figcap="<b>Figure 22.</b> Guidance trades diversity for adherence. It is not free.",
        notes=(
            "If faces look plastic and over-contrasted, the first thing to check is guidance, not the LoRA. "
            "Drop from 7.5 to 6 and compare. The second thing is the VAE and the number of steps."
        ),
    ),
    # ------------------------------------------------------------------ 35
    dict(
        layout="table",
        kicker="Landscape",
        title="The model landscape, by T4 feasibility",
        deck="Bigger models are not automatically better for a small domain. They are, however, automatically bigger.",
        headers=["Model", "Params", "Native", "Train on T4?", "Notes"],
        rows=[
            ["Stable Diffusion 1.5", "860 M", "512", '<span class="ok">✓ yes</span>', "the pragmatic teaching model"],
            ["SDXL", "2.6 B", "1024", '<span class="mid">⚠ possible</span>', "8-bit, checkpointing, 6–10 h"],
            ["SD 3.5 Medium", "2.5 B", "1024", '<span class="mid">⚠ tight</span>', "MMDiT; 24 GB comfortable"],
            ["FLUX.1 dev", "12 B", "1024", '<span class="no">✗ no</span>', "A100 / H100 territory"],
        ],
        note="Parameter counts are approximate and refer to the denoiser, not the text encoder or VAE.",
        bigidea="Train small, generate big. <em>The concepts transfer.</em>",
        notes=(
            "The honest advice: learn on SD 1.5, then move to SDXL when you have an A100 or a Modal budget. "
            "The concepts transfer one-to-one. The command changes; the recipe does not."
        ),
    ),
    # ------------------------------------------------------------------ 36
    dict(
        layout="section",
        num="05",
        kicker="Act five",
        title="1,113 faces.<br><em>One T4.</em>",
        blurb="Now we make it concrete: the dataset, the curation, the exact command, and the six ways it goes wrong.",
        points=[
            ("Prepare", "Audit, crop, deduplicate, caption."),
            ("Train", "LoRA r=16, 450 steps at 384 px, ≈ 20 minutes."),
            ("Evaluate", "Sample grids, holdout faces, checkpoint selection."),
        ],
        notes="Act five is the recipe. Everything before this was scaffolding for these slides.",
    ),
    # ------------------------------------------------------------------ 37
    dict(
        layout="imagegrid",
        kicker="The dataset",
        title="1,113 faces, honestly described",
        deck="889 train · 107 validation · 117 test. Portrait-heavy, celebrity-skewed, and lower resolution than we would like.",
        images=[
            "../assets/dataset/sample-00.jpg",
            "../assets/dataset/sample-01.jpg",
            "../assets/dataset/sample-02.jpg",
            "../assets/dataset/sample-03.jpg",
            "../assets/dataset/sample-04.jpg",
            "../assets/dataset/sample-05.jpg",
            "../assets/dataset/sample-06.jpg",
            "../assets/dataset/sample-07.jpg",
            "../assets/dataset/sample-08.jpg",
            "../assets/dataset/sample-09.jpg",
            "../assets/dataset/sample-10.jpg",
            "../assets/dataset/sample-11.jpg",
        ],
        rows=2,
        cols=6,
        figcap="<b>Figure 23.</b> Twelve training images. Median source size is roughly 239 × 281 px. No licence field on the dataset card.",
        notes=(
            "Be explicit about the limitations. The dataset is a convenience sample of public figures. It is "
            "not a representative sample of Kenya's 50-plus communities. The images are small. And the "
            "dataset card has no licence, which matters for anything beyond a personal demo."
        ),
    ),
    # ------------------------------------------------------------------ 38
    dict(
        layout="cards",
        kicker="Curation",
        title="Twenty minutes here saves three hours",
        deck="A checklist you can automate in a notebook cell. Run it before you run the GPU.",
        cols=3,
        bigidea="The dataset is the model's only teacher.",
        cards=[
            ("01", "Deduplicate", "Perceptual hash (pHash). Near-duplicates upweight one face and cause memorisation."),
            ("02", "Filter blur", "Laplacian variance below a threshold. One soft image teaches softness."),
            ("03", "Find the face", "RetinaFace or InsightFace. Crop with margin; exclude images with no face."),
            ("04", "Check resolution", "Reject below 256 px on the short side, or upscale with Real-ESRGAN."),
            ("05", "Balance colour", "Check for orange/green casts. A skewed dataset produces a skewed model."),
            ("06", "Split + document", "Hold out 10% of identities. Record provenance and consent."),
        ],
        notes=(
            "The dataset already has train/validation/test splits, so use them. But note that the splits are "
            "random by image, not by identity. A stricter evaluation holds out entire people."
        ),
    ),
    # ------------------------------------------------------------------ 39
    dict(
        layout="twocol",
        kicker="Preprocessing",
        title="Square, 384, consistent",
        deck="Every image goes through the same deterministic pipeline. Consistency is more valuable than the perfect crop.",
        bullets=[
            ("Crop", "centre on the detected face, with ~30% margin. Square aspect ratio."),
            ("Resize", "384 × 384, Lanczos. The data is ~240 px; 384 keeps the detail without paying for invented pixels."),
            ("Normalise", "scale to [−1, 1]. The diffusers script handles this; do not double-normalise."),
            ("Do not flip", "horizontal flips break asymmetric features and can harm likeness. Keep them off."),
        ],
        figure="preprocess",
        figcap="<b>Figure 24.</b> The same rule for every image. Strip EXIF; keep the pixels.",
        notes=(
            "If your sources are below 300 px, Real-ESRGAN 2× before cropping gives the model more high-"
            "frequency detail to learn. It is hallucinated detail, but it is better than blur. Be honest "
            "about that trade-off."
        ),
    ),
    # ------------------------------------------------------------------ 40
    dict(
        layout="twocol",
        kicker="The prompt",
        title="One rare token to bind them",
        deck="A trigger token is a label for the concept. It should be rare in the base model's vocabulary and consistent everywhere.",
        bullets=[
            ("Trigger", "knyface. Short, unlikely, and never used for anything else."),
            ("Template", "photo of knyface person, a Kenyan face, natural skin texture, soft light."),
            ("Why a phrase", "the model needs a class word ('person', 'face') to anchor anatomy. The token carries the identity."),
            ("Upgrade", "per-image captions (age, attire, setting) reduce entanglement. More work, better control."),
        ],
        figure="prompt",
        figcap="<b>Figure 25.</b> The trigger sits early in the prompt, in every caption, in every validation grid.",
        notes=(
            "DreamBooth's single-prompt mode is the simplest path. It works well for a domain LoRA. The "
            "limitation: everything in the prompt gets bound to the token, including the lighting and "
            "composition. Per-image captions fix that, at the cost of more preparation."
        ),
    ),
    # ------------------------------------------------------------------ 41
    dict(
        layout="code",
        kicker="The command",
        title="The exact run, from a clean Colab",
        deck="Clone diffusers at a pinned tag, install the training extras, and launch. This is the whole recipe.",
        code='''pip install diffusers==0.42.1 transformers==5.22.1 accelerate==1.15.0 peft==0.21.2 \\
  bitsandbytes==0.50.2 "torchao>=0.16.0"
curl -O https://raw.githubusercontent.com/huggingface/diffusers/v0.42.1/examples/dreambooth/train_dreambooth_lora.py

accelerate launch train_dreambooth_lora.py \\
  --pretrained_model_name_or_path="stable-diffusion-v1-5/stable-diffusion-v1-5" \\
  --instance_data_dir="/content/data/train" \\
  --output_dir="/content/knyface-lora" \\
  --instance_prompt="photo of knyface person, a Kenyan face" \\
  --resolution=384 --center_crop \\
  --train_batch_size=1 --gradient_accumulation_steps=4 \\
  --learning_rate=1e-4 --lr_scheduler=cosine --lr_warmup_steps=50 \\
  --max_train_steps=450 --checkpointing_steps=150 \\
  --mixed_precision=fp16 --gradient_checkpointing \\
  --use_8bit_adam --enable_xformers_memory_efficient_attention \\
  --rank=16 --seed=42''',
        caption="≈ 20 minutes on a free T4 · checkpoint every 150 steps · resume with --resume_from_checkpoint",
        notes=(
            "The training script is a single file. You do not need to clone the repo or install it — you "
            "need the five packages it imports and the file itself, pinned to the same tag as your "
            "diffusers version. If you use a newer tag, check the argument names: they do change. "
            "The pins are exact, including torchao's floor, because an unpinned install is how the "
            "last run died. "
            "The one flag that will bite you is --report_to=none, which every older tutorial shows: "
            "accelerate 1.x no longer accepts \"none\" and dies at startup with 'Unsupported logging "
            "capability'. Leave the flag out instead."
        ),
    ),
    # ------------------------------------------------------------------ 42
    dict(
        layout="table",
        kicker="Hyperparameters",
        title="Every dial, and why it is set there",
        deck="These are not magic numbers. Each one is a response to the T4's memory and the dataset's size.",
        headers=["Setting", "Value", "Why"],
        rows=[
            ["Resolution", "384", "2.7 s/step; the source images are only ~240 px"],
            ["LoRA rank / alpha", "16 / 16", "enough capacity for a domain, 14 MB file"],
            ["Learning rate", "1e-4 cosine", "stable for LoRA; decays to zero"],
            ["Warmup", "50 steps", "avoids an early divergence spike"],
            ["Batch × accumulation", "1 × 4", "effective batch 4 inside 16 GB"],
            ["Max steps", "450", "≈ 2.0 epochs; 900 is safer if you have time"],
            ["Precision", "fp16", "T4 has fast fp16; no bf16"],
            ["Optimiser", "AdamW 8-bit", "≈ 25% less optimizer state"],
        ],
        notes=(
            "If you change one thing, change steps. 1000 is conservative, 2000 is risky on this dataset. "
            "Checkpoint every 300 and pick with your eyes. The learning rate is the second most sensitive."
        ),
    ),
    # ------------------------------------------------------------------ 43
    dict(
        layout="table",
        kicker="Out of memory",
        title="OOM is a budget problem, not a failure",
        deck="When the T4 runs out, spend less memory somewhere. These levers are ordered by impact.",
        headers=["Lever", "Saves", "Flag"],
        rows=[
            ["Gradient checkpointing", "~40% activations", "--gradient_checkpointing"],
            ["8-bit Adam", "~25% optimizer state", "--use_8bit_adam"],
            ["Batch size 1", "large", "--train_batch_size=1"],
            ["Resolution 384", "~45% compute", "--resolution=384"],
            ["xformers attention", "~20% attention", "--enable_xformers_memory_efficient_attention"],
            ["Close other GPU apps", "varies", "Runtime → Disconnect and delete runtime"],
        ],
        note="Change one lever at a time. If it still OOMs at 384 with checkpointing, the dataset or the script is the problem.",
        bigidea="If it still fails at 384 px, the problem is the data, not the GPU.",
        notes=(
            "On Colab, 'Runtime → Disconnect and delete runtime' is not a joke. A stale notebook can hold "
            "GPU memory. Also check that you are actually on a T4 and not a CPU runtime."
        ),
    ),
    # ------------------------------------------------------------------ 44
    dict(
        layout="twocol",
        kicker="Monitoring",
        title="Watch the samples, not the loss",
        deck="Every 150 steps, generate the same four prompts with the same seed. The grid is your real dashboard.",
        bullets=[
            ("Step 150", "the trigger is weak. Faces are generic. This is normal."),
            ("Step 300", "likeness emerges. Skin tone and lighting start to match the dataset."),
            ("Step 450", "the sweet spot for most runs. Check diversity across seeds."),
            ("past 450", "risk of memorisation: the same face, the same composition, every time."),
        ],
        figure="loss",
        figcap="<b>Figure 26.</b> Loss is a compass, not a destination. Sample grids are the destination.",
        notes=(
            "The validation prompt should include the trigger and vary the rest: 'photo of knyface person, "
            "studio light', '... outdoor, golden hour', '... black and white'. If all four look identical, "
            "you have overfit."
        ),
    ),
    # ------------------------------------------------------------------ 45
    dict(
        layout="cards",
        kicker="Failure modes",
        title="Six ways it goes wrong — and the fix",
        deck="Almost every disappointing LoRA is one of these. Diagnose with a fixed prompt grid before changing hyperparameters.",
        cols=3,
        bigidea="Diagnose with your eyes before you touch the learning rate.",
        cards=[
            ("01", "Memorisation", "One face for every seed. → fewer steps, lower rank, more data, add caption variety."),
            ("02", "Underfitting", "No Kenyan likeness at all. → more steps, higher LR, check the trigger in captions."),
            ("03", "Colour cast", "Orange or green skin. → rebalance the dataset, lower LR, check the VAE."),
            ("04", "Fried images", "Crunchy, over-saturated, burnt. → lower guidance (6), lower LR, more steps."),
            ("05", "Prompt ignored", "Trigger does nothing. → raise rank to 32, more steps, verify the token is rare."),
            ("06", "Mode collapse", "Same pose and background. → diversify data, add per-image captions."),
        ],
        notes=(
            "A useful debugging order: data first, then guidance, then steps, then rank, then learning rate. "
            "Beginners tend to change the learning rate first; it is usually the last thing that matters."
        ),
    ),
    # ------------------------------------------------------------------ 46
    dict(
        layout="code",
        kicker="Inference",
        title="The prompt recipe",
        deck="A good LoRA can still be ruined by a bad prompt. Keep the trigger early and the style words specific.",
        code='''prompt = ("photo of knyface person, Kenyan, natural skin texture, "
          "soft window light, 50mm, shallow depth of field")
negative = "cartoon, 3d render, plastic skin, blurry, deformed, watermark"

image = pipe(
    prompt=prompt,
    negative_prompt=negative,
    num_inference_steps=28,      # DPM-Solver++
    guidance_scale=6.5,          # adherence vs diversity
    height=512, width=512,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]
image.save("knyface-42.png")''',
        caption="Generate four seeds, pick one, upscale 2×. Do not ask the LoRA to do everything.",
        notes=(
            "The 50mm and shallow depth of field are not magic — they are dataset statistics. If your "
            "dataset is studio headshots, ask for studio headshots. Prompt in the direction the data "
            "actually points."
        ),
    ),
    # ------------------------------------------------------------------ 47
    dict(
        layout="section",
        num="06",
        kicker="Act six",
        title="A model in a folder<br>is <em>a hobby.</em>",
        blurb="A model behind a URL is a product. We will host the weights, build two interfaces, and talk about the ethics of faces.",
        points=[
            ("Hugging Face", "Weights, model card, and a free Space."),
            ("Modal", "Serverless GPU, scale to zero, a real API."),
            ("Ethics", "Consent, law, and the deepfake question."),
        ],
        notes="Act six turns the artefact into something another person can use.",
    ),
    # ------------------------------------------------------------------ 48
    dict(
        layout="code",
        kicker="Hugging Face",
        title="Host the weights where people already look",
        deck="A model repo is a git repo with a README that machines and humans both read.",
        code='''# 1. authenticate (new CLI)
hf auth login

# 2. create the repo (or let upload create it)
hf repo create lyle-mlengineer/kenyan-faces-sd15-lora \\
  --repo-type model

# 3. upload the adapter + model card
hf upload lyle-mlengineer/kenyan-faces-sd15-lora \\
  ./knyface-lora pytorch_lora_weights.safetensors

# 4. load it anywhere
pipe.load_lora_weights(
    "lyle-mlengineer/kenyan-faces-sd15-lora",
    weight_name="pytorch_lora_weights.safetensors")''',
        caption="Model card YAML: license · base_model · library_name: diffusers · pipeline_tag: text-to-image",
        notes=(
            "The model card is not paperwork. It is the interface: base model, trigger word, intended use, "
            "limitations, licence. A model without a card is a binary blob. The HF widget will not run a "
            "LoRA by itself, so link to the Space for a live demo."
        ),
    ),
    # ------------------------------------------------------------------ 49
    dict(
        layout="code",
        kicker="Hugging Face Space",
        title="A demo in forty lines",
        deck="Gradio SDK, one GPU decorator, and a queue. ZeroGPU makes a public demo possible without a credit card.",
        code='''import gradio as gr, torch, spaces
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler

pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    torch_dtype=torch.float16).to("cuda")
pipe.load_lora_weights("lyle-mlengineer/kenyan-faces-sd15-lora")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)

@spaces.GPU(duration=60)
def generate(prompt, negative, steps, cfg, seed):
    g = torch.Generator("cuda").manual_seed(int(seed))
    return pipe(prompt=prompt, negative_prompt=negative,
                num_inference_steps=int(steps), guidance_scale=cfg,
                generator=g).images[0]

gr.Interface(generate, [...], gr.Image()).launch()''',
        caption="requirements.txt: diffusers · transformers · accelerate · peft · gradio · spaces",
        notes=(
            "ZeroGPU is shared, so the queue is real. Set duration to 60 seconds and keep the resolution "
            "at 512. For a private or high-traffic demo, Modal is the better tool."
        ),
    ),
    # ------------------------------------------------------------------ 50
    dict(
        layout="twocol",
        kicker="Modal",
        title="Serverless GPUs, one decorator away",
        deck="Package the app as an image, mount the weights as a volume, and let Modal schedule the GPU.",
        bullets=[
            ("Image", "Debian + Python 3.11 + torch + diffusers. Built once, cached."),
            ("Volume", "the LoRA adapter lives at /weights. Downloaded once, reused across cold starts."),
            ("GPU", "L4 or A10G. Scale to zero when idle; keep one warm for a demo."),
            ("Interface", "the same Gradio Blocks, served as an ASGI app, plus a JSON endpoint."),
        ],
        figure="modal",
        figcap="<b>Figure 28.</b> Cold start is 30–60 s. For a live talk, set min_containers=1.",
        notes=(
            "Modal's pitch is simple: write Python, get a container with a GPU, pay per second. The volume "
            "is the key detail — without it, every cold start re-downloads the base model."
        ),
    ),
    # ------------------------------------------------------------------ 51
    dict(
        layout="cards",
        kicker="Two interfaces",
        title="The same model, two front doors",
        deck="One for the notebook, one for the internet. Both are Gradio Blocks, so the code is nearly identical.",
        cols=2,
        bigidea="Ship the boring interface. <em>The model is the interesting part.</em>",
        cards=[
            ("COLAB", "Inline, zero setup", "demo.launch(share=True) gives a temporary public URL. Perfect for a workshop; it dies when the runtime dies."),
            ("MODAL", "Deployed, persistent", "modal deploy app/modal_app.py gives a stable HTTPS URL, an API, and autoscaling. Perfect for a portfolio."),
        ],
        notes=(
            "The UI itself is deliberately boring: prompt, negative prompt, steps, guidance, seed, a 2×2 "
            "gallery. Boring is good. The interesting part is the model, not the interface."
        ),
    ),
    # ------------------------------------------------------------------ 52
    dict(
        layout="code",
        kicker="Repo tour",
        title="What is in the box",
        deck="Clone, install, download, train, demo. Five commands and a notebook.",
        code='''kenyan-faces/
├── notebooks/kenyan_faces_finetune_colab.ipynb   # the whole run
├── scripts/
│   ├── prepare_dataset.py      # audit, crop, dedupe
│   ├── train_lora.py           # thin wrapper around diffusers
│   └── inference.py            # CLI generation
├── app/
│   ├── modal_app.py            # serverless deployment
│   └── ui.py                   # shared Gradio Blocks
├── docs/                       # this deck + handbook
└── assets/dataset/             # 12 credited samples''',
        caption="Quickstart: git clone → pip install -r requirements.txt → python scripts/prepare_dataset.py → train → demo",
        notes=(
            "The notebook is the primary path for beginners. The scripts are the same logic, factored for "
            "reuse. The Modal app imports the shared UI so there is one interface to maintain."
        ),
    ),
    # ------------------------------------------------------------------ 53
    dict(
        layout="cards",
        kicker="Ethics & law",
        title="A face is not a style",
        deck="Everything in this deck is legal to learn from in some jurisdictions and illegal to deploy in others. Consent is the dividing line.",
        cols=2,
        bigidea="Publicly available is not the same as consent.",
        cards=[
            ("01", "Consent", "Written permission for every identifiable person. The dataset card has no licence field — treat that as a blocker for commercial use."),
            ("02", "Kenya DPA 2019", "Faces are personal data. Processing needs a lawful basis: consent, contract, or legitimate interest. Document it."),
            ("03", "Synthetic media", "Label outputs. Watermark where possible. Never present a generated face as a real person."),
            ("04", "Abuse", "No sexual content, no minors, no impersonation, no political deepfakes. Provide a takedown path."),
        ],
        notes=(
            "This is not legal advice. It is a checklist for a responsible builder. The dataset is a "
            "convenience sample of public figures; public availability is not the same as consent to be "
            "turned into a generative model. If you publish the weights, publish the limitations too."
        ),
    ),
    # ------------------------------------------------------------------ 54
    dict(
        layout="pipeline",
        kicker="Next",
        title="Four ways to take this further",
        deck="The recipe is a starting point. Each of these is a weekend, not a research project.",
        steps=[
            ("01", "Your own data", "Swap in a consented, higher-resolution dataset. Keep the same pipeline."),
            ("02", "SDXL or FLUX", "Move to a bigger base on Modal or an A100. The concepts transfer."),
            ("03", "Identity control", "Add IP-Adapter or a face embedding for a specific person, with consent."),
            ("04", "A real product", "Add auth, rate limits, moderation, and a gallery. Ship it."),
        ],
        notes=(
            "The most valuable upgrade is data, not architecture. A consented, high-resolution, diverse "
            "dataset will improve results more than swapping SD 1.5 for SDXL."
        ),
    ),
    # ------------------------------------------------------------------ 55
    dict(
        layout="quote",
        quote="The model does not know what a face is.<br>It knows what <em>your data</em> looks like.",
        attr="The first lesson of fine-tuning",
        notes=(
            "Close on this. It reframes the whole talk: the model is a mirror of the dataset, including its "
            "biases and its gaps. That is both the opportunity and the responsibility."
        ),
    ),
    # ------------------------------------------------------------------ 56
    dict(
        layout="end",
        title="Asante.",
        subtitle="Questions, datasets, and the inevitable 'can it do my face?'",
        links=[
            ("Dataset", "huggingface.co/datasets/lyle-mlengineer/kenyan-celeb-faces"),
            ("Code", "github.com/lyle-mlengineer/kenyan-faces"),
            ("Deck", "docs/Kenyan-Faces-Slides.pdf"),
        ],
        notes="Thank the audience. Point them at the notebook first, the handbook second.",
    ),
]
