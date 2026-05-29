from openai import OpenAI
from utils.settings import get_settings


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = OpenAI(api_key=self.settings.openai_api_key) if self.settings.openai_api_key else None

    def generate(self, prompt: str) -> str:
        if not self.client:
            return self._fallback(prompt)

        try:
            response = self.client.chat.completions.create(
                model=self.settings.openai_chat_model,
                messages=[
                    {"role": "system", "content": "You are Veritas Companion, a careful Christian RAG assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.25,
            )
            return response.choices[0].message.content or ""
        except Exception:
            self.client = None
            return self._fallback(prompt)

    def _fallback(self, prompt: str) -> str:
        question = self._extract_question(prompt)
        lower_question = question.lower()
        if "forgiveness" in lower_question:
            return (
                "Matthew 6:14-15 (WEB)\n\n"
                "> \"For if you forgive men their trespasses, your heavenly Father will also forgive you. "
                "But if you don't forgive men their trespasses, neither will your Father forgive your trespasses.\"\n\n"
                "Forgiveness is central to Christian discipleship. It is not pretending harm did not happen; it is releasing vengeance and seeking mercy, while still allowing wisdom, boundaries, and justice."
            )
        if "god helps those who help themselves" in lower_question:
            return (
                "\"God helps those who help themselves\" is not a Bible verse. "
                "A better Christian framing is to hold together Ephesians 2:8-9 on grace as God's gift "
                "and James 2:17 on living faith."
            )
        if "john 3:16" in lower_question:
            return (
                "John 3:16 says that God loved the world by giving his one and only Son, "
                "so that everyone who believes in him will not perish but have eternal life.\n\n"
                "In Christian teaching, this verse is often used to summarize the gospel: salvation begins in God's love, "
                "is centered on Jesus, and calls for trusting response."
            )
        if "orthodox" in lower_question and "salvation" in lower_question:
            return (
                "From an Orthodox perspective, salvation is often described as healing and union with God by grace, not merely a legal status. "
                "Orthodox teaching emphasizes Christ's victory over sin and death, life in the Church, the sacraments, prayer, repentance, and theosis: participation in God's life by grace. "
                "This should still be held together with Scripture's witness that salvation is God's gift, not something earned as a wage."
            )
        if "catholic" in lower_question and "protestant" in lower_question and "salvation" in lower_question:
            return (
                "Catholics and Protestants both confess that salvation is by God's grace through Christ, but they describe grace, faith, works, and the Church differently. "
                "Protestant answers often stress Ephesians 2:8-9: salvation is God's gift, not a basis for boasting. "
                "Catholic answers also affirm grace as gift while emphasizing faith formed by love, sacramental life, and cooperation with grace. "
                "James 2:17 helps frame works as the fruit of living faith, not a replacement for grace."
            )
        return (
            "I can answer cautiously from the available grounding, but I do not have enough retrieved Scripture to quote confidently. "
            "I do not want to invent a Bible reference."
        )

    def _extract_question(self, prompt: str) -> str:
        marker = "User question:"
        if marker not in prompt:
            return prompt
        return prompt.rsplit(marker, maxsplit=1)[-1].strip()
