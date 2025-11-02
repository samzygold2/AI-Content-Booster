from __future__ import annotations
from typing import List, Dict, Tuple
import math
import re

# Optional C# service client
try:  # pragma: no cover - optional import
    from .csharp_client import suggest_hashtags as csharp_suggest_hashtags  # type: ignore
except Exception:  # pragma: no cover
    csharp_suggest_hashtags = None  # type: ignore

# Lightweight, pure-Python TF-IDF-ish keyword extraction and hashtag ranking.
# This is intentionally simple and shippable without heavy deps.

_STOPWORDS = {
    "a","an","the","and","or","for","to","of","in","on","with","is","are","was","were","be","as","by","at","from","it","this","that","these","those","your","our","you","we","us","they","their","i"
}

_TOKEN_RE = re.compile(r"[A-Za-z0-9_#@]+")

# Small sample hashtag inventory per platform; can be replaced by DB/trends.
# Each entry is (hashtag, tokens_for_semantics)
_BASE_HASHTAGS: Dict[str, List[Tuple[str, List[str]]]] = {
    "generic": [
        ("ai", ["ai","artificial","intelligence","ml","gpt","models","automation"]),
        ("machinelearning", ["ml","machine","learning","models","training","inference"]),
        ("productivity", ["workflow","time","optimize","efficiency","tools","tips"]),
        ("marketing", ["marketing","content","growth","brand","ads","campaign"]),
        ("contentmarketing", ["content","marketing","copy","social","media","strategy"]),
        ("startup", ["startup","founder","build","launch","saas","mvp"]),
        ("design", ["design","ux","ui","interfaces","wireframe","prototyping"]),
        ("coding", ["code","programming","dev","software","bug","feature"]),
        ("javascript", ["js","javascript","node","react","frontend"]),
        ("python", ["python","fastapi","flask","data","scripts"]),
        ("video", ["video","shorts","reels","tiktok","vertical","9:16","edit"]),
        ("photography", ["photo","camera","shoot","lightroom","edit"]),
        ("fitness", ["fitness","workout","gym","health","wellness"]),
        ("travel", ["travel","trip","adventure","explore","tour"]),
        ("food", ["food","recipe","cook","taste","kitchen"]),
        ("finance", ["finance","invest","stocks","money","wealth"]),
        ("education", ["learn","education","study","course","lesson"]),
    ],
    "X": [
        ("SocialMedia", ["tweet","threads","social","media","x","twitter"]),
        ("GrowthHacking", ["growth","rate","engagement","reach","algo"]),
    ],
    "Instagram": [
        ("Reels", ["reels","vertical","shortform","music","trend"]),
        ("InstaGrowth", ["instagram","ig","creator","reel","story"]),
    ],
    "LinkedIn": [
        ("LinkedInTips", ["linkedin","b2b","career","network","professional"]),
        ("PersonalBranding", ["brand","credibility","authority","portfolio"]),
    ],
    "TikTok": [
        ("TikTokTips", ["tiktok","fyp","short","viral","trend"]),
        ("CreatorEconomy", ["creator","economy","ugc","sponsor"]),
    ],
    "YouTube": [
        ("YouTubeShorts", ["shorts","youtube","vertical","views","subscribers"]),
        ("CreatorTips", ["creator","tips","channel","analytics"]),
    ],
}

# Soft trends per platform; boosts score multiplier for named tags
_TRENDS: Dict[str, List[str]] = {
    "X": ["GrowthHacking","ai","productivity"],
    "Instagram": ["Reels","design","contentmarketing"],
    "LinkedIn": ["PersonalBranding","education","startup"],
    "TikTok": ["TikTokTips","video","ai"],
    "YouTube": ["YouTubeShorts","CreatorTips","coding"],
}


def _tokenize(text: str) -> List[str]:
    tokens = [t.lower() for t in _TOKEN_RE.findall(text)]
    return [t for t in tokens if t not in _STOPWORDS]


def _tf(tokens: List[str]) -> Dict[str, float]:
    tf: Dict[str, float] = {}
    for t in tokens:
        tf[t] = tf.get(t, 0.0) + 1.0
    n = float(len(tokens)) or 1.0
    for k in list(tf.keys()):
        tf[k] /= n
    return tf


def _idf(docs: List[List[str]]) -> Dict[str, float]:
    import math
    vocab = set([t for doc in docs for t in set(doc)])
    idf: Dict[str, float] = {}
    total_docs = float(len(docs))
    for term in vocab:
        df = sum(1 for doc in docs if term in doc)
        idf[term] = math.log((total_docs + 1.0) / (df + 1.0)) + 1.0
    return idf


def _tfidf_vec(tokens: List[str], idf: Dict[str, float]) -> Dict[str, float]:
    tfv = _tf(tokens)
    return {t: tfv.get(t, 0.0) * idf.get(t, 0.0) for t in idf.keys()}


def _cosine(a: Dict[str, float], b: Dict[str, float]) -> float:
    # Compute cosine similarity between sparse dict vectors
    dot = 0.0
    for k, av in a.items():
        bv = b.get(k)
        if bv:
            dot += av * bv
    na = math.sqrt(sum(v*v for v in a.values())) or 1e-9
    nb = math.sqrt(sum(v*v for v in b.values())) or 1e-9
    return dot / (na * nb)


def _inventory_for(platform: str) -> List[Tuple[str, List[str]]]:
    base = list(_BASE_HASHTAGS.get("generic", []))
    plat = _BASE_HASHTAGS.get(platform, [])
    return base + plat


def suggest_hashtags(text: str, platform: str, is_short_form: bool = False) -> List[str]:
    # Try C# service first if available
    if csharp_suggest_hashtags:
        try:
            csharp_res = csharp_suggest_hashtags(text, platform, is_short_form)
            if csharp_res:
                return csharp_res
        except Exception:
            pass  # fallback to Python implementation

    platform = platform.strip() or "generic"
    inv = _inventory_for(platform)
    if not inv:
        inv = _BASE_HASHTAGS["generic"]

    text_tokens = _tokenize(text)
    docs = [text_tokens] + [tokens for (_, tokens) in inv]
    idf = _idf(docs)
    text_vec = _tfidf_vec(text_tokens, idf)

    ranked: List[Tuple[str, float]] = []
    for tag, tokens in inv:
        tag_vec = _tfidf_vec(tokens, idf)
        score = _cosine(text_vec, tag_vec)
        # Trend boost
        if tag in _TRENDS.get(platform, []):
            score *= 1.1
        if is_short_form and ("short" in tokens or "vertical" in tokens or "reels" in tokens or "shorts" in tokens):
            score *= 1.05
        ranked.append((tag, score))

    ranked.sort(key=lambda x: x[1], reverse=True)

    # ensure distinct, friendly hashtag strings with '#'
    seen = set()
    results: List[str] = []
    for tag, _ in ranked:
        if tag.lower() in seen:
            continue
        seen.add(tag.lower())
        results.append(f"#{tag}")
        if len(results) >= 5:
            break

    return results
