"""Text cleaning for the topic model: the stopword list, the tokenizer and the removal of the site's page furniture."""
import re

# NLTK's English stopword list, frozen at the 179-word version (NLTK 3.9 added 19 contractions)
STOPWORDS = set("""
i me my myself we our ours ourselves you you're you've you'll you'd your yours yourself yourselves
he him his himself she she's her hers herself it it's its itself they them their theirs themselves
what which who whom this that that'll these those am is are was were be been being have has had
having do does did doing a an the and but if or because as until while of at by for with about
against between into through during before after above below to from up down in out on off over
under again further then once here there when where why how all any both each few more most other
some such no nor not only own same so than too very s t can will just don don't should should've now
d ll m o re ve y ain aren aren't couldn couldn't didn didn't doesn doesn't hadn hadn't hasn hasn't
haven haven't isn isn't ma mightn mightn't mustn mustn't needn needn't shan shan't shouldn shouldn't
wasn wasn't weren weren't won won't wouldn wouldn't
""".split())


def tokenize(text):
    words = (w.strip("'") for w in re.findall(r"[a-z']+", text.lower()))
    return [w for w in words if len(w) > 2 and w not in STOPWORDS]


def clean_prose(headline, narrative):
    """Drops the site's repeated-headline prefix and its Sources / metadata block."""
    prefix = re.match(r"^Home " + re.escape(headline) + r"\s*" + re.escape(headline) + r"\s*[A-Za-z]+\.?\s*\d{4}\s*", narrative)
    sources, method = narrative.find("Sources: ["), narrative.find("editorial methodology")
    block = re.search(r"Published [A-Za-z]+ \d{1,2}, \d{4} by Vibe Graveyard", narrative)
    if prefix and block and sources == -1 and method == -1 and "\u2197" in narrative:
        # Newer layout (one page): the metadata block runs from "Published <date> by Vibe Graveyard" to the last reference arrow; the story continues after it
        return (narrative[prefix.end():block.start()].strip() + " " + narrative[narrative.rfind("\u2197") + 1:].strip()).strip()
    if not prefix or sources == -1 or method == -1:
        raise ValueError(f"Page layout not recognised for '{headline}': the site's template has changed since 2026-09-23, "
                         "so the metadata block cannot be removed. Use the archived pages (see README).")
    return (narrative[prefix.end():sources].strip() + " " + narrative[narrative.find(".", method) + 1:].strip()).strip()
