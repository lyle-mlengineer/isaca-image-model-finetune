# Faces of Kenya — fine-tuning an image model on a free T4
#
#   make help          list targets
#   make setup         runtime dependencies (torch, diffusers, gradio)
#   make setup-dev     + deck/handbook toolchain
#   make data train infer ui
#   make deck slides docs
#
PY      ?= python3
PY_ABS  := $(abspath $(PY))
CHROME  ?= google-chrome
OUT     ?= docs
BUILD   ?= build

.DEFAULT_GOAL := help
.PHONY: help setup setup-dev data train infer ui space deck slides docs notebook assets clean

help:  ## show this list
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[1m%-12s\033[0m %s\n", $$1, $$2}'

setup:  ## install runtime dependencies
	$(PY) -m pip install -r requirements.txt

setup-dev: setup  ## install runtime + deck/handbook toolchain
	$(PY) -m pip install -r requirements-dev.txt

data:  ## download, audit, crop and caption the dataset → data/train
	$(PY) scripts/prepare_dataset.py --out data/train --size 384

train:  ## fine-tune the LoRA → lora/knyface (≈70 min on a T4, 384px/1500 steps)
	$(PY) scripts/train_lora.py --dataset data/train --output lora/knyface

infer:  ## generate four seeds + a contact sheet → renders/
	$(PY) scripts/inference.py --out renders

ui:  ## launch the Gradio interface on http://localhost:7860
	$(PY) app/ui.py

space:  ## print the three files to upload to a Hugging Face Space
	@echo "Create a Gradio Space with ZeroGPU hardware, then upload:"
	@echo "  app/ui.py                 → app.py"
	@echo "  app/space/README.md       → README.md"
	@echo "  app/space/requirements.txt → requirements.txt"

assets:  ## re-download fonts and the 12 credited dataset samples
	$(PY) scripts/fetch_assets.py
	$(PY) scripts/make_static_fonts.py

deck:  ## render the slide deck → docs/Kenyan-Faces-Deck.pdf
	cd slides && $(PY_ABS) build_html.py
	cd slides && $(CHROME) --headless --disable-gpu --no-sandbox \
	  --allow-file-access-from-files --hide-scrollbars --no-pdf-header-footer \
	  --virtual-time-budget=15000 \
	  --print-to-pdf=../$(OUT)/Kenyan-Faces-Deck.pdf file://$$PWD/deck.html
	@echo "wrote $(OUT)/Kenyan-Faces-Deck.pdf"

slides:  ## build the editable PowerPoint → docs/Kenyan-Faces-Slides.pptx
	cd slides && $(PY_ABS) render_figures.py
	cd slides && $(PY_ABS) build_pptx.py

docs:  ## build the handbook PDF + DOCX → docs/
	$(PY) scripts/build_docs.py

notebook:  ## regenerate the Colab notebook from scripts/build_notebook.py
	$(PY) scripts/build_notebook.py

clean:  ## remove build artefacts (keeps trained weights and renders)
	rm -rf $(BUILD) slides/_figure.html
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
