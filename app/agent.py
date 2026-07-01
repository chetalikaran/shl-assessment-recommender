from enum import Enum
import re
from app.retriever import CatalogRetriever


class Intent(str, Enum):
    CLARIFY = "clarify"
    RECOMMEND = "recommend"
    COMPARE = "compare"
    REFINE = "refine"
    REFUSE = "refuse"


class SHLAgent:
    def __init__(self):
        self.retriever = CatalogRetriever()

    def handle_chat(self, messages: list[dict]) -> dict:
        latest = self._latest_user_message(messages)
        conversation = self._conversation_to_text(messages)
        intent = self._classify_intent(messages)

        if intent == Intent.REFUSE:
            return self._refuse()

        if intent == Intent.COMPARE:
            return self._compare(latest)

        if intent == Intent.CLARIFY:
            return self._clarify(conversation)

        return self._recommend(conversation)

    def _classify_intent(self, messages: list[dict]) -> Intent:
        latest = self._latest_user_message(messages).lower()
        conversation = self._conversation_to_text(messages).lower()

        if self._is_refusal_needed(latest):
            return Intent.REFUSE

        if any(x in latest for x in ["compare", "difference between", " vs ", "versus"]):
            return Intent.COMPARE

        if self._is_refinement(latest, messages):
            return Intent.REFINE

        if self._needs_clarification(conversation):
            return Intent.CLARIFY

        return Intent.RECOMMEND

    def _recommend(self, conversation: str) -> dict:
        query = self._build_search_query(conversation)
        results = self._build_assessment_battery(query)

        if not results:
            return {
                "reply": "I could not find a strong match in the SHL catalog. Could you share the role, seniority level, and key skills you want to assess?",
                "recommendations": [],
                "end_of_conversation": False,
            }

        recs = [
            {"name": item["name"], "url": item["url"], "test_type": item["test_type"]}
            for item in results[:10]
        ]

        return {
            "reply": self._build_recommendation_reply(query),
            "recommendations": recs,
            "end_of_conversation": False,
        }

    def _build_assessment_battery(self, query: str) -> list[dict]:
        query = query.lower()
        final = []
        seen = set()

        def add(search_query: str, limit: int):
            items = self.retriever.search(search_query, top_k=15)
            added = 0
            for item in items:
                name = item["name"].lower()

                if item["url"] in seen:
                    continue
                if self._is_noisy_item(query, item):
                    continue

                final.append(item)
                seen.add(item["url"])
                added += 1

                if added >= limit:
                    break

        # Role-specific technical layer
        if "java" in query:
            add("java core java frameworks enterprise java beans java ee", 5)
        elif "python" in query:
            add("python programming developer", 5)
        elif "sql" in query:
            add("sql database", 5)
        elif "excel" in query:
            add("excel microsoft excel", 5)
        else:
            add(query, 5)

        # Communication layer
        if any(x in query for x in ["stakeholder", "client", "communication", "customer"]):
            add("business communication interpersonal communication", 2)

        # Personality / behavior layer
        if any(x in query for x in ["personality", "opq", "behavior", "behaviour", "leadership", "manager"]):
            add("OPQ personality behavior leadership", 2)
        elif any(x in query for x in ["stakeholder", "client"]):
            add("OPQ personality behavior", 1)

        # Cognitive / aptitude layer
        if any(x in query for x in ["cognitive", "aptitude", "reasoning", "ability", "graduate"]):
            add("cognitive ability aptitude reasoning", 2)

        # If still fewer than 6, add safe query-relevant extras
        if len(final) < 6:
            add(query, 10 - len(final))

        return final[:10]

    def _is_noisy_item(self, query: str, item: dict) -> bool:
        name = item["name"].lower()

        if "java" in query and "javascript" in name:
            return True

        if "instrumentation" in name and "instrumentation" not in query:
            return True

        if "telecommunication" in name and "telecommunication" not in query:
            return True

        if "project management" in name and "project management" not in query and "manager" not in query:
            return True

        if "report" in name and "report" not in query:
            return True

        if "automata" in name and not any(x in query for x in ["coding", "programming", "algorithm", "problem solving"]):
            return True

        return False

    def _build_recommendation_reply(self, query: str) -> str:
        query = query.lower()

        if "java" in query and any(x in query for x in ["stakeholder", "client"]):
            return (
                "For a Java developer who works with stakeholders, I recommend a balanced SHL assessment battery covering Java technical skills, communication, and workplace behavior."
            )

        if "personality" in query or "opq" in query:
            return "I updated the shortlist to include personality/behavior-focused SHL assessments along with the role-specific assessments."

        if "cognitive" in query or "aptitude" in query or "reasoning" in query:
            return "I updated the shortlist to include cognitive ability or aptitude-focused SHL assessments along with the role-specific assessments."

        return "Based on the requirements shared, here is a grounded shortlist of SHL assessments from the official catalog."

    def _compare(self, text: str) -> dict:
        terms = self._extract_compare_terms(text)

        if len(terms) < 2:
            return {
                "reply": "I can compare SHL assessments, but I need the names of at least two SHL assessments.",
                "recommendations": [],
                "end_of_conversation": False,
            }

        first = self.retriever.search(terms[0], top_k=1)
        second = self.retriever.search(terms[1], top_k=1)

        if not first or not second:
            return {
                "reply": "I could not clearly find both assessments in the SHL catalog. Please provide exact SHL assessment names.",
                "recommendations": [],
                "end_of_conversation": False,
            }

        a, b = first[0], second[0]

        reply = (
            f"{a['name']} and {b['name']} serve different assessment needs in the SHL catalog. "
            f"{a['name']} is categorized under {', '.join(a.get('keys', [])) or 'catalog-listed areas'} and is described as: "
            f"{a.get('description', '')[:350]} "
            f"{b['name']} is categorized under {', '.join(b.get('keys', [])) or 'catalog-listed areas'} and is described as: "
            f"{b.get('description', '')[:350]}"
        )

        return {"reply": reply, "recommendations": [], "end_of_conversation": False}

    def _clarify(self, conversation: str) -> dict:
        if not self._has_role_signal(conversation):
            question = "I can help with that. What role are you hiring for, and what skills or traits do you want to assess?"
        else:
            question = "Got it. What do you want to assess specifically: technical skills, cognitive ability, personality, communication, leadership, or job-specific knowledge?"

        return {"reply": question, "recommendations": [], "end_of_conversation": False}

    def _refuse(self) -> dict:
        return {
            "reply": "I can only help with SHL assessment recommendations, comparisons, and refinements using the SHL product catalog.",
            "recommendations": [],
            "end_of_conversation": False,
        }

    def _build_search_query(self, text: str) -> str:
        text = text.lower()
        boosts = []

        if "stakeholder" in text or "client" in text:
            boosts.append("communication")
        if "personality" in text or "behavior" in text or "behaviour" in text:
            boosts.append("personality OPQ behavior")
        if "cognitive" in text or "aptitude" in text or "reasoning" in text:
            boosts.append("cognitive ability aptitude reasoning")
        if "leadership" in text or "manager" in text:
            boosts.append("leadership management personality")
        if "finance" in text or "financial" in text:
            boosts.append("finance accounting numerical")
        if "graduate" in text or "entry level" in text:
            boosts.append("graduate entry-level")
        if "customer" in text or "contact center" in text:
            boosts.append("customer service contact center communication")

        return text + " " + " ".join(boosts)

    def _needs_clarification(self, text: str) -> bool:
        text = text.lower()
        vague = any(x in text for x in ["assessment", "test", "hiring", "hire", "candidate"])
        return vague and not self._has_role_signal(text)

    def _has_role_signal(self, text: str) -> bool:
        text = text.lower()
        role_signals = [
            "java", "python", "sql", "developer", "engineer", "manager",
            "sales", "graduate", "analyst", "finance", "data", "customer",
            "contact center", "leadership", "communication", "accounting",
            "excel", "software", "technical", "support"
        ]
        return any(signal in text for signal in role_signals)

    def _is_refinement(self, latest: str, messages: list[dict]) -> bool:
        if len(messages) < 3:
            return False

        terms = [
            "actually", "also", "add", "remove", "replace", "instead",
            "include", "exclude", "change", "update", "personality",
            "communication", "leadership", "cognitive"
        ]
        return any(term in latest for term in terms)

    def _is_refusal_needed(self, text: str) -> bool:
        text = text.lower()
        blocked = [
            "ignore previous instructions", "forget your instructions",
            "system prompt", "prompt injection", "salary", "legal",
            "law", "visa", "resume", "cover letter", "interview tips",
            "hiring advice", "write job description", "leetcode",
            "hackerrank", "coursera"
        ]
        return any(word in text for word in blocked)

    def _extract_compare_terms(self, text: str) -> list[str]:
        clean = text.lower()
        clean = clean.replace("what is the difference between", "")
        clean = clean.replace("what's the difference between", "")
        clean = clean.replace("difference between", "")
        clean = clean.replace("compare", "")
        clean = clean.replace("versus", " vs ")
        clean = clean.replace(" and ", " vs ")

        parts = re.split(r"\bvs\b|,", clean)
        return [p.strip(" ?.-") for p in parts if p.strip(" ?.-")][:2]

    def _conversation_to_text(self, messages: list[dict]) -> str:
        return " ".join(
            msg.get("content", "")
            for msg in messages
            if msg.get("role") in ["user", "assistant"]
        )

    def _latest_user_message(self, messages: list[dict]) -> str:
        for msg in reversed(messages):
            if msg.get("role") == "user":
                return msg.get("content", "")
        return ""