# vibe-graveyard — the topic-model figure in the Epilogue

Figure package for `@fig-week-13-vibe-graveyard` in `weeks/13-epilogue.qmd`: a
thematic analysis of 463 AI-failure stories posted to
[Vibe Graveyard](https://vibegraveyard.ai/), drawn as one word cloud per topic.

> **An early prototype by two undergraduates.** This analysis was designed and
> built by **Hannah Johns** and **Luc NeJame**, two undergraduates. It is a
> first pass at the method, not a finished study, and is included here as a
> mock-up. Their
> full working repository, including the scraper, the exploratory models and
> their notes, is at
> <https://github.com/Social-Science-Collaboratory/aigap> (the files here come
> from its `Reproducable repo/` folder at commit `bec6363`).

![](figures/topics_k9.png)

Each panel shows a topic's short title, its word cloud (word size = NMF
weight), its number of stories, and a QR code linking to one hand-picked story
from that topic.

## Run it

The book includes `figures/topics_k9.png` as a static image; Quarto does not
run this code. To regenerate it you need Python 3.12, since the pinned versions
do not install on newer Pythons:

```sh
cd figure-packages/vibe-graveyard
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/03_fit_topics.py     # writes data/topic_words.csv, data/topics.csv
python scripts/04_topic_cards.py    # writes figures/topics_k9.png
```

These two steps reproduce the figure in the book byte for byte. Don't commit
the `.venv/` folder.

## Data

| file | contents |
| --- | --- |
| `data/stories.json` | headline, URL and text of each of the 463 stories, as retrieved on 2026-09-23 |
| `data/titles_k9.csv` | the students' hand-written topic titles, short titles, colours and anchor words |
| `data/qr_choices.csv` | the story each topic's QR code links to |
| `data/topic_words.csv`, `data/topics.csv` | outputs of `03_fit_topics.py` |

`stories.json` was produced by the students' `01_scrape.py` and `02_parse.py`
(in the source repository) from an archive of the story pages. The live site
has changed since retrieval, so rebuilding it from the site would not reproduce
the figure.

## Method

TF-IDF (`min_df = 5`, `max_df = 0.6`, NLTK English stopwords) and NMF
(`k = 9`, `nndsvda` initialization, seed 42) on each story's text. Each fitted
topic is matched to its hand-written title by the title's five anchor words,
and the script stops if a match is unclear. Topics are numbered by size.

Fonts: IBM Plex, under the SIL Open Font License (`fonts/OFL-IBMPlex.txt`).
