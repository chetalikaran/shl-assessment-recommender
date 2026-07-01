from app.catalog_loader import load_catalog


class CatalogRetriever:
    def __init__(self):
        self.catalog = load_catalog()

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        query = query.lower()
        query_words = set(query.split())
        scored_items = []

        primary_skills = self._primary_skills(query)

        for item in self.catalog:
            score = 0

            name = item["name"].lower()
            description = item["description"].lower()
            keys = " ".join(item.get("keys", [])).lower()
            job_levels = " ".join(item.get("job_levels", [])).lower()

            for word in query_words:
                if word in name:
                    score += 5
                if word in keys:
                    score += 3
                if word in description:
                    score += 1
                if word in job_levels:
                    score += 1

            # Primary technical skill should dominate ranking.
            for skill in primary_skills:
                if skill in name:
                    score += 35
                elif skill in description:
                    score += 8

            boosts = {
                "communication": ["communication", "interpersonal", "business communication"],
                "stakeholder": ["communication", "interpersonal", "business communication"],
                "client": ["communication", "interpersonal", "business communication"],
                "personality": ["personality", "opq", "behavior", "behaviour"],
                "leadership": ["leadership", "management", "manager"],
                "manager": ["leadership", "management", "manager"],
                "finance": ["finance", "financial", "accounting", "numerical"],
                "analyst": ["analysis", "numerical", "data"],
                "graduate": ["graduate", "entry-level"],
                "customer": ["customer service", "contact center"],
                "contact": ["customer service", "contact center"],
            }

            for trigger, related_terms in boosts.items():
                if trigger in query:
                    for related in related_terms:
                        if related in name:
                            score += 10
                        if related in description:
                            score += 3
                        if related in keys:
                            score += 2

            if any(term in query for term in ["mid-level", "mid level", "4 years", "3 years"]):
                if "mid-professional" in job_levels or "general population" in job_levels:
                    score += 3
                if "graduate" in name:
                    score -= 8

            if "graduate" not in query and "graduate" in name:
                score -= 6

            if "report" in name and "report" not in query:
                score -= 10

            if "development report" in name and "development" not in query:
                score -= 12

            # Avoid unrelated telecom results for Java/stakeholder cases.
            if "telecommunication" in name and "telecommunication" not in query:
                score -= 20

            if score > 0:
                scored_items.append((score, item))

        scored_items.sort(key=lambda x: x[0], reverse=True)
        return [item for score, item in scored_items[:top_k]]

    def _primary_skills(self, query: str) -> list[str]:
        skills = []
        for skill in ["java", "python", "sql", "excel"]:
            if skill in query:
                skills.append(skill)
        return skills