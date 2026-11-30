"""Fits TF-IDF + NMF with k = 9 topics, matches each topic to its hand-written title by anchor words, and writes the topic words and each topic's hand-picked QR story (data/qr_choices.csv)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer

from text_utils import clean_prose, tokenize

ROOT = Path(__file__).resolve().parents[1]
K = 9
TOP_WORDS = 40

with open(ROOT / "data" / "stories.json") as f:
    stories = json.load(f)
tfidf = TfidfVectorizer(tokenizer=tokenize, lowercase=False, min_df=5, max_df=0.6)
X = tfidf.fit_transform([clean_prose(s["headline"], s["narrative"]) for s in stories])
vocab = np.array(tfidf.get_feature_names_out())

model = NMF(n_components=K, init="nndsvda", random_state=42, max_iter=500)
W, H = model.fit_transform(X), model.components_
by_size = np.argsort(-np.bincount(W.argmax(1), minlength=K), kind="stable")

titles = pd.read_csv(ROOT / "data" / "titles_k9.csv")            # short, title, colour, anchor (five words that mark the topic)
chosen = dict(pd.read_csv(ROOT / "data" / "qr_choices.csv").values)   # short title -> slug of the story the QR code links to
if set(titles.short) != set(chosen):
    raise ValueError("data/qr_choices.csv must name one story for each title in data/titles_k9.csv.")
sizes = np.bincount(W.argmax(1), minlength=K)[by_size]


def title_row(t):
    """Row of titles_k9.csv for fitted topic t: the title whose anchor words appear most among the topic's 20 top words.
    Stops unless the match is clear (4+ of 5 anchors, and 2+ more than the runner-up)."""
    found = set(vocab[np.argsort(-H[t])[:20]])
    score = np.array([len(found & set(a.split())) for a in titles["anchor"]])
    first, second = np.argsort(-score)[:2]
    if score[first] < 4 or score[first] - score[second] < 2:
        raise ValueError(f"Cannot match a title to a topic whose top words are {list(vocab[np.argsort(-H[t])[:10]])}: anchor scores {score.tolist()}. "
                         "The corpus or settings changed; check data/titles_k9.csv.")
    return int(first)


matched = [title_row(t) for t in by_size]
if sorted(matched) != list(range(K)):
    raise ValueError(f"Two topics matched the same title (rows {matched}); check the anchor words in data/titles_k9.csv.")

words, top = [], []
for rank, t in enumerate(by_size, start=1):
    for i in np.argsort(-H[t])[:TOP_WORDS]:
        words.append((rank, vocab[i], round(float(H[t, i]), 5)))
    best = next(i for i, s in enumerate(stories) if s["slug"] == chosen[titles.short[matched[rank - 1]]])   # the hand-picked QR story
    top.append((rank, stories[best]["headline"], round(float(W[best, t]), 3), stories[best]["url"]))

pd.DataFrame(words, columns=["topic", "word", "weight"]).to_csv(ROOT / "data" / "topic_words.csv", index=False)
labels = titles.iloc[matched][["title", "short", "colour"]].reset_index(drop=True)
labels.insert(0, "topic", range(1, K + 1))                      # topic number = rank by size (ties keep NMF order)
labels["n"] = sizes
topics = labels.merge(pd.DataFrame(top, columns=["topic", "headline", "weight", "url"]), on="topic")
topics.to_csv(ROOT / "data" / "topics.csv", index=False)

print("topic sizes:", sizes.tolist())
print("titles by topic:", titles.short[matched].tolist())
