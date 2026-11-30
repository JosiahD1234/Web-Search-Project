import re
import string
from bs4 import BeautifulSoup

# Designated profile headings seen on CPP Civil Engineering faculty pages
TARGET_HEADINGS = {
    "about me",
    "about",
    "biography",
    "education",
    "licenses and certifications",
    "certifications and licenses",
    "teaching",
    "courses taught",
    "selected publications and presentations",
    "publications",
    "research interests",
    "research",
}

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "or", "that",
    "the", "to", "was", "were", "will", "with",
}


# -------------------------------------------------------------------------
# FUNCTION: clean_whitespace
# SPECIFICATION: collapses consecutive whitespace characters into single
#                spaces and trims leading/trailing whitespace
# RETURNS: cleaned string
# -------------------------------------------------------------------------
def clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


# -------------------------------------------------------------------------
# FUNCTION: normalize_heading
# SPECIFICATION: normalizes a heading string by lowercasing, stripping
#                punctuation, and collapsing extra whitespace
# RETURNS: normalized heading string
# -------------------------------------------------------------------------
def normalize_heading(text: str) -> str:
    cleaned = clean_whitespace(text).lower()
    return cleaned.translate(str.maketrans("", "", string.punctuation))

# -------------------------------------------------------------------------
# FUNCTION: extract_faculty_content
# SPECIFICATION: extracts searchable faculty profile text from raw HTML,
#                excluding global page chrome (nav, header, footer, scripts)
# RETURNS: extracted and cleaned profile text string
# -------------------------------------------------------------------------
def extract_faculty_content(html: str) -> str:
    if not html:
        return ""

    soup = BeautifulSoup(html, "html.parser")

    # Remove non-content and global template chrome
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer"]):
        tag.decompose()

    container = soup.find("main") or soup.find(id="main") or soup.body or soup
    sections: list[str] = []

    # Collect text following recognized profile headings
    for heading in container.find_all(["h2", "h3", "h4"]):
        heading_key = normalize_heading(heading.get_text(" ", strip=True))
        if heading_key in TARGET_HEADINGS:
            parts: list[str] = [heading.get_text(" ", strip=True)]
            for sibling in heading.find_next_siblings():
                if sibling.name in {"h2", "h3", "h4"}:
                    break
                sibling_text = clean_whitespace(sibling.get_text(" ", strip=True))
                if sibling_text:
                    parts.append(sibling_text)
            if len(parts) > 1:
                sections.append(" ".join(parts))

    if sections:
        return clean_whitespace(" ".join(sections))

    # Fallback if a CE faculty page uses a slightly different heading structure
    return clean_whitespace(container.get_text(" ", strip=True))

#-------------------------------------------------------------------------
# FUNCTION: _strip_plural_s
# SPECIFICATION: removes a trailing "s" from tokens longer than 3 characters
#                when not ending in "ss" to reduce simple plural over-stemming
# RETURNS: token with trailing plural "s" removed if applicable
#-------------------------------------------------------------------------
def strip_plural(token: str) -> str:
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


#-------------------------------------------------------------------------
# FUNCTION: tokenize_and_normalize
# SPECIFICATION: normalizes text (lowercasing and punctuation removal),
#                splits into tokens, optionally removes trailing plural "s",
#                and optionally filters stop words
# RETURNS: list of normalized string tokens
#-------------------------------------------------------------------------
def tokenize_and_normalize(
    text: str,
    remove_stop_words: bool = False,
    custom_stop_words: set[str] | None = None,
    strip_plural_s: bool = True,
) -> list[str]:
    if not text:
        return []

    lowered = text.lower()
    no_punct = lowered.translate(str.maketrans("", "", string.punctuation))
    tokens = no_punct.split()

    if strip_plural_s:
        tokens = [strip_plural(tok) for tok in tokens]

    if remove_stop_words:
        stops = custom_stop_words if custom_stop_words is not None else STOP_WORDS
        tokens = [tok for tok in tokens if tok not in stops]

    return tokens
