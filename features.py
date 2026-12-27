"""Inference subset of notebooks/FeatureEngineering.ipynb."""
import re
import unicodedata

import pandas as pd

VERSION_PATTERNS = {
    "is_remix":            r"\b(?:remix|re-?mix|rmx|mix|edit|vip|bootleg)\b",
    "is_live_version":     r"\blive\b",
    "is_acoustic_ver":     r"\bacoustic\b|\bunplugged\b",
    "is_remaster":         r"\bremaster",
    "is_instr_ver":        r"\binstrumental\b|\bkaraoke\b|\bbacking track\b",
    "is_altered_speed":    r"\bsped up\b|\bslowed\b|\breverb\b|\bnightcore\b",
    "is_cover_or_tribute": r"\bcover\b|\btribute\b|\bin the style of\b|\boriginally performed\b",
}

TEXT_COLS = ["title_len_chars", "title_n_words", "title_has_parens", "title_has_dash_suffix",
             "title_non_latin", "title_has_feat", *VERSION_PATTERNS, "is_version_variant",
             "title_equals_album", "album_is_compilation", "album_is_soundtrack"]


NON_LATIN = r"[\u0250-\u1DFF\u2C00-\uFFEF]"
FEAT_TITLE = r"\b(?:feat\.?|ft\.|featuring)\b"
FEAT_SUFFIX = r"\b(?:feat\.?|ft\.?|featuring|with)\b"
ALBUM_COMP = (r"\b(?:greatest hits|best of|the best|hits|collection|compilation|essentials|anthology|"
              r"now that|playlist|top \d+|biggest|ultimate|decade|the very best)\b")
ALBUM_OST = r"\b(?:soundtrack|ost|motion picture|original score|music from|cast recording)\b"


def norm_title(s: str) -> str:
    """Song identity: drops (...)/[...] and ' - ...' suffixes, punctuation and case."""
    s = unicodedata.normalize("NFKC", s).lower()
    stripped = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", s)
    stripped = re.sub(r"\s+-\s+.*$", "", stripped)
    for cand in (stripped, s):  # fall back if the title was only a parenthetical
        out = re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", cand)).strip()
        if out:
            return out
    return ""


def title_suffix(s: str) -> str:
    """Text inside (...)/[...] and after ' - ', where version info lives."""
    parts = re.findall(r"[\(\[]([^\)\]]*)[\)\]]", s)
    m = re.search(r"\s-\s(.*)$", s)
    if m:
        parts.append(m.group(1))
    return " ".join(parts).lower()


def add_text_features(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    title, suffix = d.track_name, d.track_name.map(title_suffix)
    normed = title.map(norm_title)
    album = d.album_name.str.lower()

    d["title_len_chars"] = title.str.len()
    d["title_n_words"] = title.str.split().str.len()
    d["title_has_parens"] = title.str.contains(r"[\(\[]").astype(int)
    d["title_has_dash_suffix"] = title.str.contains(r"\s-\s").astype(int)
    d["title_non_latin"] = title.str.contains(NON_LATIN).astype(int)
    d["title_has_feat"] = (title.str.lower().str.contains(FEAT_TITLE)
                           | suffix.str.contains(FEAT_SUFFIX)).astype(int)
    for name, pattern in VERSION_PATTERNS.items():
        d[name] = suffix.str.contains(pattern).astype(int)
    d["is_version_variant"] = d[list(VERSION_PATTERNS)].max(axis=1)
    d["title_equals_album"] = (normed == d.album_name.map(norm_title)).astype(int)
    d["album_is_compilation"] = album.str.contains(ALBUM_COMP).astype(int)
    d["album_is_soundtrack"] = album.str.contains(ALBUM_OST).astype(int)
    return d
