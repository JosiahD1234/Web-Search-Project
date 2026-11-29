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

# Optional stop words if your team decides to filter them in your report
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "or", "that",
    "the", "to", "was", "were", "will", "with",
}


def _clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _normalize_heading(text: str) -> str:
    cleaned = _clean_whitespace(text).lower()
    return cleaned.translate(str.maketrans("", "", string.punctuation))


def extract_faculty_content(html: str) -> str:
    """
    Extracts designated searchable faculty profile content from raw HTML,
    excluding global page chrome (navigation, headers, footers, scripts, styles).
    Falls back to main/body text if specific section headings aren't matched.
    """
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
        heading_key = _normalize_heading(heading.get_text(" ", strip=True))
        if heading_key in TARGET_HEADINGS:
            parts: list[str] = [heading.get_text(" ", strip=True)]
            for sibling in heading.find_next_siblings():
                if sibling.name in {"h2", "h3", "h4"}:
                    break
                sibling_text = _clean_whitespace(sibling.get_text(" ", strip=True))
                if sibling_text:
                    parts.append(sibling_text)
            if len(parts) > 1:
                sections.append(" ".join(parts))

    if sections:
        return _clean_whitespace(" ".join(sections))

    # Fallback if a CE faculty page uses a slightly different heading structure
    return _clean_whitespace(container.get_text(" ", strip=True))


def tokenize_and_normalize(
    text: str,
    remove_stop_words: bool = False,
    custom_stop_words: set[str] | None = None,
) -> list[str]:
    """
    Normalizes text (lowercase, punctuation removal) and splits into tokens.
    Keep `remove_stop_words` aligned with your report's Stop-word definition
    and apply this same function to both indexed documents and search queries.
    """
    if not text:
        return []

    lowered = text.lower()
    no_punct = lowered.translate(str.maketrans("", "", string.punctuation))
    tokens = no_punct.split()

    if remove_stop_words:
        stops = custom_stop_words if custom_stop_words is not None else STOP_WORDS
        tokens = [tok for tok in tokens if tok not in stops]

    return tokens


if __name__ == "__main__":
    sample_html = """
    <html>
      <header><nav>Skip to content Civil Engineering</nav></header>
      <main>
        <h2>About Me</h2>
        <p>Dr. Example focuses on geotechnical engineering and sustainable infrastructure.</p>
        <h2>Research Interests</h2>
        <ul>
          <li>Soil mechanics and slope stability</li>
          <li>Sustainable construction materials</li>
        </ul>
      </main>
      <footer>Copyright 2026 Cal Poly Pomona</footer>
    </html>
    """
    extracted = extract_faculty_content(sample_html)
    tokens = tokenize_and_normalize(extracted)
    print("Extracted:", extracted)
    print("Tokens:", tokens)