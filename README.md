# Project 1: Rule-Based AI Chatbot — Thambi Bot

A warm, funny, Tanglish-speaking (English + casual Tamil written in English letters) rule-based CLI chatbot built for **DecodeLabs** using **only the Python 3 standard library** (zero external packages, zero ML APIs).

## Features

- **Unique Tanglish Personality**: Replies as `Thambi Bot:` with friendly, humorous Tanglish responses.
- **Input Sanitization**: Normalizes inputs with lowercase conversion, whitespace collapsing, and trailing punctuation removal (`?`, `!`, `.`).
- **Rich Knowledge Base**: Dictionary-backed responses covering 12+ intents (`hello`, `hi`, `vanakkam`, `how are you`, `what is your name`, `what can you do`, `who made you`, `thanks`, `help`, `joke`, `motivate me`, `tell me a fact`, and more).
- **Name Memory**: Asks for your name at startup (`Unga peru enna?`), personalizes greetings, and updates mid-chat via `my name is <name>` or `en peru <name>`.
- **Typo Tolerance (Fuzzy Matching)**: Uses `difflib.get_close_matches(..., cutoff=0.75)` to recover from typos like `helo`, `how r u`, and `whats ur name` with a helpful `(Did you mean '...'?)` note.
- **Mood Detection**: Detects happy (`happy`, `great`, `super`, `nalla`) and sad (`sad`, `tired`, `bore`, `stress`, `kashtam`) keywords for celebratory or empathetic replies.
- **Dynamic Utilities**: Live `time`, `date`, and safe manual arithmetic (`calculate 12 * 4` supporting `+`, `-`, `*`, `/` without `eval()`).
- **Mini Games**:
  - `play game` / `game`: Number Guessing Game (1–10) with a nested loop and `quit` exit.
  - `rock paper scissors` / `rps`: Rock-Paper-Scissors with win/loss/draw score tracking.
- **Random Variety & Easter Eggs**: Randomized pools for jokes, motivations, and facts, plus hidden replies (`who is the best`, `open the pod bay doors`, `sing a song`).
- **Session Stats & Chat Logging**: `stats` displays messages sent, unknown questions, and session duration; conversations are saved with timestamps to `chat_log.txt` on exit.
- **Terminal Polish**: ANSI colors (green bot, cyan prompt, yellow warnings) with automatic non-TTY fallback, toggleable `TYPING_EFFECT`, ASCII art banner, and graceful `Ctrl+C` / `EOFError` handling.

## How to Run

From inside the `rule_based_chatbot` folder:

```bash
python chatbot.py
```

To run the unit test suite:

```bash
python -m unittest test_chatbot.py -v
```

## Supported Commands

| Command / Input | Description | Example |
| :--- | :--- | :--- |
| `hello`, `hi`, `vanakkam` | Personalized Tanglish greeting | `HELLO!` |
| `how are you` | Ask how Thambi Bot is doing | `  how are you  ` |
| `what is your name`, `who made you`, `what can you do` | Bot identity and capabilities | `whats ur name` |
| `my name is <name>` / `en peru <name>` | Update remembered user name | `en peru Karthik` |
| Mood keywords | Celebratory or empathetic response | `I am sad` / `super` |
| `joke`, `motivate me`, `tell me a fact` | Random joke, quote, or fact | `joke` |
| `time`, `date` | Current local time or date | `time` |
| `calculate <a> <op> <b>` | Safe math (`+`, `-`, `*`, `/`) | `calculate 12 * 4` |
| `play game` / `game` | Guess the number (1–10) | `play game` |
| `rock paper scissors` / `rps` | Play Rock Paper Scissors | `rock paper scissors` |
| `stats` | Messages sent, unknowns, duration | `stats` |
| `help` | Formatted commands menu | `help` |
| `thanks` | Polite reply | `thanks` |
| `exit`, `quit`, `bye`, `goodbye`, `poitu varen` | Save `chat_log.txt` and exit | `bye` |

## Architecture: The IPO Model

`chatbot.py` follows the classic **Input – Process – Output (IPO)** pattern inside the continuous `while True:` loop:

1. **INPUT**: Reads raw text from `input()`, runs `sanitize()` to lowercase, collapse extra spaces, and strip trailing punctuation.
2. **PROCESS**: Updates message counters/history and routes `clean_input` through the ordered `if / elif / else` decision pipeline in `get_response()`:
   `empty input -> exit command -> special commands -> name capture -> mood detection -> exact dictionary match -> fuzzy match -> keyword match -> fallback`.
3. **OUTPUT**: Prints the formatted `Thambi Bot:` reply (with color and optional typing effect), runs mini-games when requested, and saves the timestamped transcript to `chat_log.txt` on exit.

## Why Dictionary Lookup $O(1)$ Beats an `if-elif` Ladder $O(n)$

In a naive rule-based chatbot built with a huge `if / elif / elif ...` chain, Python evaluates each string comparison sequentially from top to bottom. For $n$ intents, matching an intent near the bottom (or hitting the fallback) takes **$O(n)$ linear time** and quickly becomes hard to read and maintain.

Using a Python `dict` (`RESPONSES`) backed by a hash table computes a hash of `clean_input` and jumps directly to the bucket in **$O(1)$ average time**, regardless of whether the knowledge base has 12 intents or 10,000 intents. Separating data (`RESPONSES`) from control flow also makes adding new intents as simple as adding a dictionary entry.

## Future Improvements (Project 2: Semantic Matching)

While rule-based matching + `difflib` handles exact phrases and minor typos well, it still relies on surface-level string similarity. In **Project 2**, Thambi Bot can be upgraded with **semantic matching**:
- **TF-IDF + Cosine Similarity** or **Sentence Embeddings** (e.g., `sentence-transformers`) to understand paraphrases like `"feeling down today"` or `"who created you"` without hardcoding every keyword.
- **Intent Confidence Thresholds** combining fast $O(1)$ dictionary lookup for exact commands with embedding similarity for open-ended natural language queries.

## Sample Conversation

```text
Thambi Bot: Vanakkam! Naan Thambi Bot. Unga peru enna?
You (Name): Arun
Thambi Bot: Vanakkam Arun! Eppadi irukinga? Type 'help' to see all commands.
Arun: HELLO!
Thambi Bot: Vanakkam Arun! Naan Thambi Bot. Eppadi irukinga?
Arun:   how are you  
Thambi Bot: Naan super-a irukken! Code ellam smooth-a oduthu. Neenga eppadi irukinga?
Arun: helo
Thambi Bot: (Did you mean 'hello'?) Vanakkam Arun! Naan Thambi Bot. Eppadi irukinga?
Arun: I am sad
Thambi Bot: Aiyo, kavalai padadhinga Arun. Ellaam sari aayidum! Venumna oru 'joke' or 'motivate me' kelunga, mood fresh aagum.
Arun: calculate 12 * 4
Thambi Bot: Calculation result: 12 * 4 = 48
Arun: joke
Thambi Bot: Oru programmer coffee kudikkama code ezhuthuna... bug-e avana debug panniduchu! Haha!
Arun: play game
Thambi Bot: Number Guessing Game start! 1-la irundhu 10-kulla oru number guess pannunga (exit-ku 'quit' type pannunga).
Game Guess (1-10): quit
Thambi Bot: Seri boss, secret number 4 dhaan! Back to chat.
Arun: stats
Thambi Bot: Session Stats -> Messages sent: 8 | Unknown questions: 0 | Duration: 0s
Arun: random xyz
Thambi Bot: Sorry, enakku purila. 'help' type pannunga.
Arun: bye
Thambi Bot: Poitu varen Arun! Take care, thirumba meet pannalam!
Thambi Bot: Conversation saved to chat_log.txt. Nandri!
```
