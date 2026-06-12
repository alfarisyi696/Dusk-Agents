import json
import os

SKILLS_PATH = os.path.join("skills", "skills.json")

class SkillRouter:
    def __init__(self):
        self.skills = self._load_skills()

    def _load_skills(self):
        with open(SKILLS_PATH, "r") as f:
            data = json.load(f)
        return data.get("skills", [])

    def route(self, user_input: str) -> str | None:
        lower_input = user_input.lower()
        for skill in self.skills:
            for trigger in skill.get("triggers", []):
                if trigger.lower() in lower_input:
                    return skill["name"]
        return None

    def get_skill_info(self, skill_name: str) -> dict | None:
        for skill in self.skills:
            if skill["name"] == skill_name:
                return skill
        return None
