import os, sys, json, textwrap, requests
from dotenv import load_dotenv
from utils.skill_router import SkillRouter

load_dotenv()

GREEN        = "\033[92m"
BRIGHT_GREEN = "\033[1;92m"
CYAN         = "\033[96m"
DARK_CYAN    = "\033[36m"
YELLOW       = "\033[93m"
WHITE        = "\033[97m"
DIM          = "\033[2m"
RESET        = "\033[0m"
RED          = "\033[91m"

BANNER_BOX = f"""
{GREEN}╔══════════════════════════════════════╗
║       < ONCHAIN AGENT >              ║
╠══════════════════════════════════════╣
║                                      ║
║  ██████╗ ██╗   ██╗███████╗██╗  ██╗  ║
║  ██╔══██╗██║   ██║██╔════╝██║ ██╔╝  ║
║  ██║  ██║██║   ██║███████╗█████╔╝   ║
║  ██║  ██║██║   ██║╚════██║██╔═██╗   ║
║  ██████╔╝╚██████╔╝███████║██║  ██╗  ║
║  ╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═╝  ║
║                                      ║
╠══════════════════════════════════════╣
║ {YELLOW}⚡ Toxic. Based. Always right.{GREEN}        ║
║ {DIM}v2.0 | Virtuals Protocol{GREEN}              ║
╚══════════════════════════════════════╝{RESET}
"""

SKILL_PATH   = os.path.join("skills", "skills.json")
PERSONA_PATH = os.path.join("config", "persona.txt")
API_KEY      = os.getenv("ANTHROPIC_API_KEY")

def load_persona():
    try:
        with open(PERSONA_PATH) as f: return f.read()
    except: return "You are DusK — toxic, blunt, onchain AI agent. Always right."

def load_skills_text():
    try:
        with open(SKILL_PATH) as f: data = json.load(f)
        return "\n".join(
            f"  - {s['name']}: {s['description']} (triggers: {', '.join(s['triggers'])})"
            for s in data.get("skills", [])
        )
    except: return ""

def ask_dusk(persona, history, user_input):
    if not API_KEY:
        return f"ANTHROPIC_API_KEY not set in .env — add it to get real AI responses."
    messages = history + [{"role": "user", "content": user_input}]
    try:
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": "claude-haiku-4-5-20251001", "max_tokens": 512, "system": persona, "messages": messages},
            timeout=30,
        )
        r.raise_for_status()
        return r.json()["content"][0]["text"].strip()
    except Exception as e:
        return f"error: {e}"

def print_user_bubble(text):
    W = 50
    lines = textwrap.wrap(text, W)
    print(f"\n{CYAN}┌─ YOU {'─' * (W - 3)}┐{RESET}")
    for l in lines:
        print(f"{CYAN}│{RESET} {WHITE}{l:<{W}}{CYAN}│{RESET}")
    print(f"{CYAN}└{'─' * (W + 2)}┘{RESET}")

def print_agent_bubble(text, skill=None):
    W = 50
    label = "DUSK" + (f" [{skill}]" if skill else "")
    lines = textwrap.wrap(text, W)
    pad = W - len(label) - 1
    print(f"\n{GREEN}┌─ {label} ⚡ {'─' * max(1, pad)}┐{RESET}")
    for l in lines:
        print(f"{GREEN}│{RESET} {BRIGHT_GREEN}{l:<{W}}{GREEN}│{RESET}")
    print(f"{GREEN}└{'─' * (W + 2)}┘{RESET}")

def print_skills_table():
    try:
        with open(SKILL_PATH) as f: data = json.load(f)
        print(f"\n{GREEN}╔═══════════════════════════════════════════════╗")
        print(f"║  ⚡ DUSK SKILLS                                ║")
        print(f"╠═══════════════╦═══════════════════════════════╣{RESET}")
        for s in data.get("skills", []):
            name = s["name"][:14].ljust(14)
            desc = s["description"][:30].ljust(30)
            print(f"{GREEN}║{RESET} {YELLOW}{name}{RESET} {GREEN}║{RESET} {WHITE}{desc:<30}{GREEN}║{RESET}")
        print(f"{GREEN}╚═══════════════╩═══════════════════════════════╝{RESET}\n")
    except: print("skills.json not found.")

def run_cli():
    os.system("clear" if os.name == "posix" else "cls")
    print(BANNER_BOX)
    print(f"{DIM}  type 'exit' to quit | 'skills' to list skills | 'clear' to reset{RESET}\n")

    persona = load_persona()
    skills_info = load_skills_text()
    if skills_info:
        persona += f"\n\nAvailable skills you can reference:\n{skills_info}"

    router  = SkillRouter()
    history = []

    while True:
        try:
            user_input = input(f"{DARK_CYAN}❯ {RESET}").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{GREEN}DusK:{RESET} later."); break

        if not user_input: continue
        if user_input.lower() in ["exit", "quit"]:
            print(f"\n{GREEN}DusK:{RESET} later."); break
        if user_input.lower() == "skills":
            print_skills_table(); continue
        if user_input.lower() == "clear":
            os.system("clear" if os.name == "posix" else "cls")
            print(BANNER_BOX); history = []; continue

        print_user_bubble(user_input)
        skill  = router.route(user_input)
        prompt = f"[Skill triggered: {skill}] {user_input}" if skill else user_input

        print(f"{DIM}  DusK is thinking...{RESET}", end="\r")
        reply = ask_dusk(persona, history, prompt)
        print("                        ", end="\r")

        print_agent_bubble(reply, skill)

        history.append({"role": "user",      "content": user_input})
        history.append({"role": "assistant", "content": reply})
        if len(history) > 20: history = history[-20:]

def run_telegram():
    try:
        from telegram import Update
        from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
        persona = load_persona()
        skills_info = load_skills_text()
        if skills_info: persona += f"\n\nAvailable skills:\n{skills_info}"
        router    = SkillRouter()
        histories = {}

        async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
            cid  = update.effective_chat.id
            text = update.message.text
            if cid not in histories: histories[cid] = []
            skill  = router.route(text)
            prompt = f"[Skill: {skill}] {text}" if skill else text
            reply  = ask_dusk(persona, histories[cid], prompt)
            histories[cid].append({"role": "user",      "content": text})
            histories[cid].append({"role": "assistant", "content": reply})
            if len(histories[cid]) > 20: histories[cid] = histories[cid][-20:]
            prefix = f"[{skill}] " if skill else ""
            await update.message.reply_text(f"⚡ DusK: {prefix}{reply}")

        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token: print(f"{RED}Error:{RESET} TELEGRAM_BOT_TOKEN not set"); return
        app = ApplicationBuilder().token(token).build()
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        print(f"{GREEN}DusK Telegram Bot running...{RESET}")
        app.run_polling()
    except ImportError:
        print("Install: pip install python-telegram-bot")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "telegram":
        run_telegram()
    else:
        run_cli()
