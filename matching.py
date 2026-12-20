"""
Automatic Matching System for the Lost Item Matching System.

Concepts demonstrated here:
  - A separate MatchingSystem class keeps all matching logic in one place
  - Collections: dictionaries hold the score breakdown, tuples hold weights
  - Exception handling: every comparison is wrapped in try / except so a
    single bad record can never crash the whole matching report

The score is a rule-based similarity calculation (NOT machine learning):
    Item name similarity      40%
    Category match            20%
    Description similarity    20%
    Location similarity       10%
    Date closeness            10%
"""

from datetime import datetime

from item_models import LostItem, FoundItem


class MatchingSystem:
    """Compares every lost report with every found report and scores them."""

    # (name, description, location, date) weights inside a 0-100 score.
    # Category is worth 20 points, the remaining four parts share 80.
    WEIGHTS = {
        "name": 40.0,
        "category": 20.0,
        "description": 20.0,
        "location": 10.0,
        "date": 10.0,
    }

    MATCH_THRESHOLD = 45.0  # below this, we do not show the pair at all

    # ------------------------------------------------------------------
    # Small comparison helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _tokenise(text):
        """Turn a sentence into a set of lowercase words (a collection).
        Small words like 'a' or 'my' are ignored."""
        stop_words = {"a", "an", "the", "my", "of", "and", "on", "in", "at", "with"}
        words = []
        current = []
        for char in str(text).lower():
            if char.isalnum():
                current.append(char)
            else:
                if current:
                    word = "".join(current)
                    if word not in stop_words and len(word) > 1:
                        words.append(word)
                    current = []
        if current:
            word = "".join(current)
            if word not in stop_words and len(word) > 1:
                words.append(word)
        return set(words)

    @classmethod
    def _similarity(cls, text_a, text_b):
        """Return 0.0 - 1.0 using word overlap (Jaccard similarity)."""
        set_a = cls._tokenise(text_a)
        set_b = cls._tokenise(text_b)
        if not set_a or not set_b:
            return 0.0
        common = set_a & set_b          # words in BOTH  (set collection)
        all_words = set_a | set_b       # words in EITHER
        return len(common) / len(all_words)

    @classmethod
    def _name_score(cls, lost, found):
        """Name score, boosted when one name fully contains the other
        ('phone' matches 'black phone')."""
        base = cls._similarity(lost.name, found.name)
        name_a = lost.name.strip().lower()
        name_b = found.name.strip().lower()
        if name_a and name_b:
            if name_a in name_b or name_b in name_a:
                base = max(base, 0.85)
        return base

    @classmethod
    def _date_score(cls, lost, found):
        """10 points if the dates are identical, falling to 0 when
        they are 7 or more days apart."""
        try:
            lost_date = datetime.strptime(lost.date, "%Y-%m-%d").date()
            found_date = datetime.strptime(found.date, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return 0.0
        gap = abs((lost_date - found_date).days)
        if gap == 0:
            return 1.0
        if gap >= 7:
            return 0.0
        return 1.0 - (gap / 7.0)

    # ------------------------------------------------------------------
    # Core scoring
    # ------------------------------------------------------------------
    def score_pair(self, lost_item, found_item):
        """Score one lost/found pair. Returns a dictionary:
        {'total': 0-100, 'breakdown': {part: (earned, possible, note)}}"""
        breakdown = {}

        try:
            name_ratio = self._name_score(lost_item, found_item)
        except Exception:
            name_ratio = 0.0
        breakdown["Item name (40%)"] = (
            round(name_ratio * self.WEIGHTS["name"], 1),
            self.WEIGHTS["name"],
            f"words in common: {name_ratio:.0%}",
        )

        try:
            category_match = 1.0 if lost_item.category == found_item.category else 0.0
        except Exception:
            category_match = 0.0
        breakdown["Category (20%)"] = (
            round(category_match * self.WEIGHTS["category"], 1),
            self.WEIGHTS["category"],
            "same category" if category_match == 1.0 else "different categories",
        )

        try:
            desc_ratio = self._similarity(lost_item.description, found_item.description)
        except Exception:
            desc_ratio = 0.0
        breakdown["Description (20%)"] = (
            round(desc_ratio * self.WEIGHTS["description"], 1),
            self.WEIGHTS["description"],
            f"words in common: {desc_ratio:.0%}",
        )

        try:
            loc_ratio = self._similarity(lost_item.location, found_item.location)
        except Exception:
            loc_ratio = 0.0
        breakdown["Location (10%)"] = (
            round(loc_ratio * self.WEIGHTS["location"], 1),
            self.WEIGHTS["location"],
            f"words in common: {loc_ratio:.0%}",
        )

        try:
            date_ratio = self._date_score(lost_item, found_item)
        except Exception:
            date_ratio = 0.0
        breakdown["Date (10%)"] = (
            round(date_ratio * self.WEIGHTS["date"], 1),
            self.WEIGHTS["date"],
            "same day" if date_ratio == 1.0 else "close" if date_ratio > 0 else "far apart",
        )

        total = round(sum(earned for earned, _possible, _note in breakdown.values()), 1)
        total = min(total, 100.0)
        return {"total": total, "breakdown": breakdown}

    def find_matches(self, items, threshold=None):
        """Compare every lost report with every found report.
        Returns a list of dictionaries sorted from highest to lowest score."""
        if threshold is None:
            threshold = self.MATCH_THRESHOLD

        lost_items = [item for item in items if isinstance(item, LostItem)]
        found_items = [item for item in items if isinstance(item, FoundItem)]

        matches = []
        for lost_item in lost_items:
            for found_item in found_items:
                try:
                    result = self.score_pair(lost_item, found_item)
                except Exception:
                    continue  # never let one bad pair crash the report
                if result["total"] >= threshold:
                    matches.append({
                        "lost": lost_item,
                        "found": found_item,
                        "total": result["total"],
                        "breakdown": result["breakdown"],
                    })

        matches.sort(key=lambda match: match["total"], reverse=True)
        return matches
