"""
Project 1: Rule-Based AI Chatbot — "Thambi Bot"
DecodeLabs AI Engineer Intern Project

A purely rule-based, Tanglish-speaking CLI chatbot built using only
the Python 3 standard library following the Input-Process-Output (IPO) model.
"""

from datetime import datetime
import difflib
import os
import random
import re
import sys
import time

# ==============================================================================
# CONFIGURATION & CONSTANTS
# ==============================================================================

BOT_NAME = "Thambi Bot"
BOT_PREFIX = f"{BOT_NAME}: "
TYPING_EFFECT = True  # Set to False to disable character-by-character typing
TYPING_DELAY = 0.02
FUZZY_CUTOFF = 0.75
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat_log.txt")

ACTION_GUESS_GAME = "__ACTION_GUESS_GAME__"
ACTION_RPS_GAME = "__ACTION_RPS_GAME__"

BANNER = r"""
  _______ _                     _     _   ____        _
 |__   __| |                   | |   (_) |  _ \      | |
    | |  | |__   __ _ _ __ ___ | |__  _  | |_) | ___ | |_
    | |  | '_ \ / _` | '_ ` _ \| '_ \| | |  _ < / _ \| __|
    | |  | | | | (_| | | | | | | |_) | | | |_) | (_) | |_
    |_|  |_| |_|\__,_|_| |_| |_|_.__/|_| |____/ \___/ \__|
         Vanakkam! Your Friendly Tanglish Rule-Based Bot
"""


def _supports_color():
    """Return True if the terminal supports ANSI escape codes."""
    if os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb":
        return False
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    if os.name == "nt":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                # Enable ENABLE_VIRTUAL_TERMINAL_PROCESSING (0x0004)
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
                return True
        except Exception:
            return False
    return True


USE_COLOR = _supports_color()
COLOR_GREEN = "\033[92m" if USE_COLOR else ""
COLOR_CYAN = "\033[96m" if USE_COLOR else ""
COLOR_YELLOW = "\033[93m" if USE_COLOR else ""
COLOR_RESET = "\033[0m" if USE_COLOR else ""

# Exit commands
EXIT_COMMANDS = {"exit", "quit", "bye", "goodbye", "poitu varen"}

# Mood keyword lists
HAPPY_WORDS = {
    "happy",
    "great",
    "super",
    "nalla",
    "awesome",
    "good",
    "santhosham",
    "excited",
    "fantastic",
}
SAD_WORDS = {
    "sad",
    "tired",
    "bore",
    "bored",
    "stress",
    "stressed",
    "kashtam",
    "kastam",
    "upset",
    "down",
}

# Variety response pools
JOKES = [
    "Oru programmer coffee kudikkama code ezhuthuna... bug-e avana debug panniduchu! Haha!",
    "Teacher: 'Why is Python so popular?' Student: 'Because athukku brackets-oda thollai illa ma'am!'",
    "Naan oru rule-based bot thaan, aana enoda humor sense 100% original! Kadi joke-na sorry boss!",
    "Wi-Fi pochu-na manushanuku life-eh pocha madhiri irukku... aana enaku offline-la kooda jolly thaan!",
]

MOTIVATIONS = [
    "Kalakkunga boss! Periya goal ellam chinna chinna step-la thaan start aagum. Keep going!",
    "Kashtam varum, aana neenga athai vida strong! One bug at a time, neenga win pannuvinga!",
    "Don't give up macha! Inniku practice pannradhu thaan nalaikku unga superpower!",
    "Slow-ah ponaalum paravala, nikkama munnaadi ponga. Success confirm!",
]

FACTS = [
    "Fun fact: Python language-ku 'Python' nu peru paambu-la irundhu varala, 'Monty Python's Flying Circus' comedy show-la irundhu vanthuchu!",
    "Tech fact: First computer bug oru nijamana moth (poochi) — 1947-la Harvard Mark II computer-kulla maattikichu!",
    "Space fact: Venus planet-la oru naal (one rotation) anga irukura oru varushatha (one orbit) vida periyadhu!",
    "Nature fact: Honey (then) eppovume kedadhu! 3000 varusham pazhaya honey kooda saapdalam!",
]

# Hidden Easter eggs
EASTER_EGGS = {
    "who is the best": "Neenga thaan boss best! Aana bot-galula naan thaan number 1 — Thambi Bot mass!",
    "open the pod bay doors": "Sorry boss, naan HAL 9000 illa, Thambi Bot! Door-lam open panna mudiyadhu, venumna oru joke sollava?",
    "sing a song": "La la la... 'Enna solla pogirai... Python code-eh nee paadugirai!' Konjam tune miss aachu, adjust pannikonga!",
}

# Fallback message
DEFAULT_FALLBACK = "Sorry, enakku purila. 'help' type pannunga."

# Knowledge base dictionary (12+ mandatory intents + helpful aliases)
RESPONSES = {
    "hello": "Vanakkam! Naan Thambi Bot. Eppadi irukinga?",
    "hi": "Hi macha! Vanakkam! Enna vishayam inniku?",
    "vanakkam": "Vanakkam! Romba santhosham unga-la paathathula. Eppadi irukinga?",
    "how are you": "Naan super-a irukken! Code ellam smooth-a oduthu. Neenga eppadi irukinga?",
    "what is your name": "En peru Thambi Bot! DecodeLabs AI Engineer intern build panna friendly Tanglish assistant.",
    "what can you do": "Naan chat pannuven, mood purinjupen, math calculate pannuven, time/date solluven, games vilayaduven, jokes & facts solluven! 'help' type panni full list paarunga.",
    "who made you": "Ennai DecodeLabs-oda oru talented AI Engineer intern Python 3 standard library mattum vachu build pannanga!",
    "thanks": "Romba nandri! Anytime ketkalam, naan ready!",
    "thank you": "Welcome boss! Innum enna venum?",
    "nandri": "Paravala boss! Always happy to help!",
    "help": (
        "Idho naan enna ellam pannuven nu list:\n"
        "  - Greetings     : hello, hi, vanakkam, how are you\n"
        "  - About Me      : what is your name, what can you do, who made you\n"
        "  - Name Memory   : my name is <name> / en peru <name>\n"
        "  - Mood Support  : share how you feel (happy, great, super, sad, tired, stress)\n"
        "  - Fun & Variety : joke, motivate me, tell me a fact\n"
        "  - Utilities     : time, date, calculate <a op b> (e.g. calculate 12 * 4)\n"
        "  - Mini Games    : play game (Guess 1-10), rock paper scissors\n"
        "  - Session Info  : stats, help\n"
        "  - Exit          : exit, quit, bye, goodbye, poitu varen\n"
        "  (Tip: Chumma Easter eggs-um try panni paarunga!)"
    ),
    "joke": JOKES[0],
    "motivate me": MOTIVATIONS[0],
    "tell me a fact": FACTS[0],
    "good morning": "Good morning! Kaalai vanakkam! Inniku super day-va amaiyattum!",
    "good night": "Good night! Nalla thoongunga, nalaikku fresh-a meet pannalam!",
}


# ==============================================================================
# HELPER FUNCTIONS (PROCESS & UTILITIES)
# ==============================================================================


def sanitize(text):
    """
    Clean raw user input:
    - strip leading/trailing whitespace
    - convert to lowercase
    - remove trailing punctuation (?, !, .)
    - collapse multiple spaces into a single space
    """
    if not text:
        return ""
    cleaned = text.strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = re.sub(r"[\s?!.]+$", "", cleaned).strip()
    return cleaned


def is_exit(text):
    """Return True if the sanitized input matches a recognized exit command."""
    return text in EXIT_COMMANDS


def fuzzy_match(text, keys):
    """
    Find the closest matching intent key using difflib with cutoff=0.75.
    Returns the matched key string or None if no close match is found.
    """
    if not text:
        return None
    matches = difflib.get_close_matches(text, list(keys), n=1, cutoff=FUZZY_CUTOFF)
    return matches[0] if matches else None


def detect_mood(text):
    """
    Detect happy or sad mood from keyword lists using whole-word matching.
    Returns 'happy', 'sad', or None.
    """
    if not text:
        return None
    words = set(re.findall(r"\b[a-z]+\b", text))
    if words & HAPPY_WORDS:
        return "happy"
    if words & SAD_WORDS:
        return "sad"
    return None


def safe_calculate(text):
    """
    Safely parse and compute basic arithmetic (+, -, *, /) without eval().
    Accepts inputs like 'calculate 5 + 3' or 'calculate 12 * 4'.
    """
    match = re.match(
        r"^calculate\s+(-?\d+(?:\.\d+)?)\s*([+\-*/])\s*(-?\d+(?:\.\d+)?)$",
        text.strip(),
    )
    if not match:
        return "Format ipdi podunga: 'calculate 12 * 4' (supports +, -, *, /)."

    left_str, operator, right_str = match.groups()
    left = float(left_str)
    right = float(right_str)

    if operator == "+":
        result = left + right
    elif operator == "-":
        result = left - right
    elif operator == "*":
        result = left * right
    elif operator == "/":
        if right == 0:
            return "Zero-ala divide panna mudiyadhu boss! Universe crash aayidum!"
        result = left / right
    else:
        return "Unsupported operator. +, -, *, / mattum use pannunga."

    if result.is_integer():
        formatted_result = str(int(result))
    else:
        formatted_result = f"{result:.4f}".rstrip("0").rstrip(".")

    return f"Calculation result: {left_str} {operator} {right_str} = {formatted_result}"


def _format_duration(start_time):
    """Format elapsed time from start_time to now as a human-readable string."""
    elapsed = max(0, int((datetime.now() - start_time).total_seconds()))
    minutes, seconds = divmod(elapsed, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m {seconds}s"
    if minutes:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"


def _personalize_greeting(reply, name):
    """Insert the user's name into a greeting reply when available."""
    if not name:
        return reply
    if reply.startswith("Vanakkam!"):
        return reply.replace("Vanakkam!", f"Vanakkam {name}!", 1)
    if reply.startswith("Hi macha!"):
        return reply.replace("Hi macha!", f"Hi {name}!", 1)
    return f"{name}, {reply}"


def _resolve_intent_reply(intent_key, state):
    """Resolve dynamic, variety, or personalized replies for a matched intent key."""
    name = state.get("name")
    if intent_key == "joke":
        return random.choice(JOKES)
    if intent_key == "motivate me":
        return random.choice(MOTIVATIONS)
    if intent_key == "tell me a fact":
        return random.choice(FACTS)
    if intent_key in ("hello", "hi", "vanakkam"):
        return _personalize_greeting(RESPONSES[intent_key], name)
    return RESPONSES[intent_key]


def _extract_name(clean_input):
    """Extract a name from 'my name is X' or 'en peru X' patterns."""
    match = re.match(r"^(?:my name is|en peru)\s+(.+)$", clean_input)
    if not match:
        return None
    raw_name = match.group(1).strip()
    if not raw_name:
        return None
    return raw_name.title()


def _keyword_match(clean_input, state):
    """Fallback keyword-based matching for multi-word user sentences."""
    if any(word in clean_input for word in ("time", "mani")):
        return f"Ippo time {datetime.now().strftime('%I:%M %p')} boss."
    if "date" in clean_input or "today" in clean_input:
        return f"Inniku date: {datetime.now().strftime('%A, %d %B %Y')}."
    if "joke" in clean_input:
        return random.choice(JOKES)
    if "motivat" in clean_input:
        return random.choice(MOTIVATIONS)
    if "fact" in clean_input:
        return random.choice(FACTS)
    if "your name" in clean_input:
        return RESPONSES["what is your name"]
    if "who made" in clean_input or "creator" in clean_input:
        return RESPONSES["who made you"]
    if "can you do" in clean_input or "features" in clean_input:
        return RESPONSES["what can you do"]
    if any(word in clean_input for word in ("hello", "hi", "vanakkam")):
        return _personalize_greeting(RESPONSES["hello"], state.get("name"))
    if any(word in clean_input for word in ("thank", "nandri")):
        return RESPONSES["thanks"]
    return None


def _format_stats(state):
    """Return a formatted session statistics string."""
    duration = _format_duration(state["start"])
    return (
        f"Session Stats -> Messages sent: {state['messages']} | "
        f"Unknown questions: {state['unknown']} | "
        f"Duration: {duration}"
    )


# ==============================================================================
# OUTPUT HELPERS
# ==============================================================================


def print_bot(message, color=COLOR_GREEN):
    """Print a bot message prefixed with 'Thambi Bot: ' and optional typing effect."""
    full_line = f"{BOT_PREFIX}{message}"
    if TYPING_EFFECT and sys.stdout.isatty():
        if color:
            sys.stdout.write(color)
        for char in full_line:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(TYPING_DELAY)
        if color:
            sys.stdout.write(COLOR_RESET)
        sys.stdout.write("\n")
        sys.stdout.flush()
    else:
        print(f"{color}{full_line}{COLOR_RESET}")


def save_log(history, filepath=LOG_FILE):
    """Save timestamped conversation entries to chat_log.txt."""
    with open(filepath, "w", encoding="utf-8") as log_file:
        log_file.write("=== Thambi Bot Chat Log ===\n")
        for entry in history:
            log_file.write(f"{entry}\n")


def _record_history(state, speaker, text):
    """Append a timestamped message to session history."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    state["history"].append(f"[{timestamp}] {speaker}: {text}")


# ==============================================================================
# MINI GAMES
# ==============================================================================


def play_guessing_game():
    """
    Number guessing mini-game (1-10) using a nested loop.
    Returns a brief summary string upon returning to the main chat.
    """
    secret = random.randint(1, 10)
    attempts = 0
    print_bot("Number Guessing Game start! 1-la irundhu 10-kulla oru number guess pannunga (exit-ku 'quit' type pannunga).")

    while True:
        try:
            raw_guess = input(f"{COLOR_CYAN}Game Guess (1-10): {COLOR_RESET}")
        except (KeyboardInterrupt, EOFError):
            print()
            print_bot("Game-la irundhu veliya varom. Back to chat!", COLOR_YELLOW)
            return "Guessing game exited early."

        guess_clean = sanitize(raw_guess)
        if not guess_clean:
            print_bot("Oru number 1-10 podunga, illana 'quit' type pannunga.", COLOR_YELLOW)
            continue

        if guess_clean in ("quit", "exit", "back"):
            print_bot(f"Seri boss, secret number {secret} dhaan! Back to chat.")
            return f"Guessing game quit after {attempts} attempts (secret was {secret})."

        if not guess_clean.isdigit():
            print_bot("Number mattum podunga boss (1 to 10)!", COLOR_YELLOW)
            continue

        guess = int(guess_clean)
        if guess < 1 or guess > 10:
            print_bot("1-la irundhu 10-kulla mattum number podunga!", COLOR_YELLOW)
            continue

        attempts += 1
        if guess < secret:
            print_bot("Konjam adhigama try pannunga! (Too low)")
        elif guess > secret:
            print_bot("Konjam kammiya try pannunga! (Too high)")
        else:
            print_bot(f"Mass! Correct-a {secret}-nu {attempts} attempts-la kandupudichitinga!")
            return f"Won guessing game in {attempts} attempts (number {secret})."


def play_rps():
    """
    Rock Paper Scissors mini-game with win/lose/draw logic and nested loop.
    Returns a summary string when returning to chat.
    """
    choices = ("rock", "paper", "scissors")
    aliases = {"r": "rock", "p": "paper", "s": "scissors"}
    wins = 0
    losses = 0
    draws = 0

    print_bot("Rock Paper Scissors start! 'rock', 'paper', 'scissors' type pannunga ('quit' to return to chat).")

    while True:
        try:
            raw_move = input(f"{COLOR_CYAN}RPS Move: {COLOR_RESET}")
        except (KeyboardInterrupt, EOFError):
            print()
            print_bot("RPS mudichutu chat-ku thirumbuvom!", COLOR_YELLOW)
            return f"RPS exited early (W:{wins} L:{losses} D:{draws})."

        move = sanitize(raw_move)
        if not move:
            print_bot("Type rock, paper, scissors, or 'quit'.", COLOR_YELLOW)
            continue

        if move in ("quit", "exit", "back"):
            print_bot(f"Nalla vilayadininga! Final Score -> Wins: {wins}, Losses: {losses}, Draws: {draws}.")
            return f"RPS finished (W:{wins} L:{losses} D:{draws})."

        move = aliases.get(move, move)
        if move not in choices:
            print_bot("Invalid move! 'rock', 'paper', or 'scissors' type pannunga.", COLOR_YELLOW)
            continue

        bot_move = random.choice(choices)
        if move == bot_move:
            draws += 1
            print_bot(f"Naanum {bot_move}! Match draw aayiduchu!")
        elif (
            (move == "rock" and bot_move == "scissors")
            or (move == "paper" and bot_move == "rock")
            or (move == "scissors" and bot_move == "paper")
        ):
            wins += 1
            print_bot(f"Naan {bot_move} poten — Neenga win pannitinga! Super!")
        else:
            losses += 1
            print_bot(f"Naan {bot_move} poten — Intha round enaku point! Haha!")


# ==============================================================================
# CORE RESPONSE ENGINE (IF-ELSE DECISION PIPELINE)
# ==============================================================================


def get_response(clean_input, state):
    """
    Determine the bot reply following the mandatory decision order:
    1. empty input
    2. exit command
    3. special commands (time, date, calculate, games, stats, variety, easter eggs, help)
    4. name capture
    5. mood detection
    6. exact dictionary match
    7. fuzzy match
    8. keyword match
    9. fallback (responses.get(clean_input, default_message))
    """
    name = state.get("name")
    name_suffix = f" {name}" if name else ""

    # 1. Empty input
    if not clean_input:
        return "Enna boss, onnume type pannala! Ethavadhu type pannunga or 'help' podunga."

    # 2. Exit command
    elif is_exit(clean_input):
        return f"Poitu varen{name_suffix}! Take care, thirumba meet pannalam!"

    # 3. Special commands
    elif clean_input == "time":
        return f"Ippo exact time: {datetime.now().strftime('%I:%M %p')}."
    elif clean_input == "date":
        return f"Inniku date: {datetime.now().strftime('%A, %d %B %Y')}."
    elif clean_input == "stats":
        return _format_stats(state)
    elif clean_input == "calculate" or clean_input.startswith("calculate "):
        return safe_calculate(clean_input)
    elif clean_input in ("play game", "game"):
        return ACTION_GUESS_GAME
    elif clean_input in ("rock paper scissors", "rps"):
        return ACTION_RPS_GAME
    elif clean_input in ("joke", "motivate me", "tell me a fact"):
        return _resolve_intent_reply(clean_input, state)
    elif clean_input in EASTER_EGGS:
        return EASTER_EGGS[clean_input]

    # 4. Name capture
    elif _extract_name(clean_input):
        captured = _extract_name(clean_input)
        state["name"] = captured
        return f"Super! Ini naan unga-la {captured} nu koopiduren! Eppadi help pannatum?"

    # 5. Mood detection
    elif detect_mood(clean_input) == "happy":
        return f"Semma{name_suffix}! Neenga happy-a irukuradhu kettu enakum romba santhosham!"
    elif detect_mood(clean_input) == "sad":
        return (
            f"Aiyo, kavalai padadhinga{name_suffix}. Ellaam sari aayidum! "
            "Venumna oru 'joke' or 'motivate me' kelunga, mood fresh aagum."
        )

    # 6. Exact dictionary match
    elif clean_input in RESPONSES:
        return _resolve_intent_reply(clean_input, state)

    # 7. Fuzzy match
    elif fuzzy_match(clean_input, RESPONSES.keys()):
        matched_key = fuzzy_match(clean_input, RESPONSES.keys())
        reply = _resolve_intent_reply(matched_key, state)
        return f"(Did you mean '{matched_key}'?) {reply}"

    # 8. Keyword match
    elif _keyword_match(clean_input, state):
        return _keyword_match(clean_input, state)

    # 9. Fallback
    else:
        state["unknown"] += 1
        return RESPONSES.get(clean_input, DEFAULT_FALLBACK)


# ==============================================================================
# MAIN LOOP (IPO ARCHITECTURE: INPUT -> PROCESS -> OUTPUT)
# ==============================================================================


def main():
    """Run the continuous Thambi Bot CLI session following the IPO model."""
    state = {
        "name": None,
        "messages": 0,
        "unknown": 0,
        "start": datetime.now(),
        "history": [],
    }

    print(f"{COLOR_GREEN}{BANNER}{COLOR_RESET}")
    welcome_prompt = "Vanakkam! Naan Thambi Bot. Unga peru enna?"
    print_bot(welcome_prompt)
    _record_history(state, BOT_NAME, welcome_prompt)

    # Capture user's name at session start
    try:
        raw_name = input(f"{COLOR_CYAN}You (Name): {COLOR_RESET}")
        cleaned_name = sanitize(raw_name)
        if cleaned_name:
            extracted = _extract_name(cleaned_name)
            state["name"] = extracted if extracted else cleaned_name.title()
            _record_history(state, "User", raw_name.strip())
            greet = f"Vanakkam {state['name']}! Eppadi irukinga? Type 'help' to see all commands."
        else:
            greet = "Paravala, guest-a pesalam! Type 'help' to see all commands."
        print_bot(greet)
        _record_history(state, BOT_NAME, greet)
    except (KeyboardInterrupt, EOFError):
        print()
        farewell = "Poitu varen! Next time pesalam!"
        print_bot(farewell, COLOR_YELLOW)
        _record_history(state, BOT_NAME, farewell)
        save_log(state["history"])
        return

    # Continuous chat loop
    while True:
        try:
            # --- INPUT ---
            user_label = state["name"] if state["name"] else "You"
            raw_input = input(f"{COLOR_CYAN}{user_label}: {COLOR_RESET}")
            clean_input = sanitize(raw_input)

            # --- PROCESS ---
            if clean_input:
                state["messages"] += 1
                _record_history(state, user_label, raw_input.strip())

            reply = get_response(clean_input, state)

            # --- OUTPUT ---
            if reply == ACTION_GUESS_GAME:
                _record_history(state, BOT_NAME, "Started Number Guessing Game.")
                summary = play_guessing_game()
                _record_history(state, BOT_NAME, summary)
                continue

            if reply == ACTION_RPS_GAME:
                _record_history(state, BOT_NAME, "Started Rock Paper Scissors.")
                summary = play_rps()
                _record_history(state, BOT_NAME, summary)
                continue

            output_color = COLOR_YELLOW if not clean_input else COLOR_GREEN
            print_bot(reply, color=output_color)
            _record_history(state, BOT_NAME, reply)

            if is_exit(clean_input):
                break

        except (KeyboardInterrupt, EOFError):
            print()
            farewell = f"Poitu varen{' ' + state['name'] if state['name'] else ''}! Chat log save panniten."
            print_bot(farewell, COLOR_YELLOW)
            _record_history(state, BOT_NAME, farewell)
            break

    save_log(state["history"])
    print_bot(f"Conversation saved to {os.path.basename(LOG_FILE)}. Nandri!", COLOR_YELLOW)


if __name__ == "__main__":
    main()
