"""Ruby's phone brain: prompts, the action format, training templates and the held-out exam (9 Nov 2026).

Two system prompts:
  LONG  - everything spelled out (personality, what she can't do offline, the action list, a Fractal fact card).
          What the base model needs to behave; ~450 tokens, which costs seconds of prompt reading on a phone.
  SHORT - persona line + what she knows about the user + the date (~80 tokens). The fine-tune is trained on SHORT,
          so the behaviour lives in the weights instead of the prompt.

Actions: one line at the end of a reply, <do>{json}</do>, which the app carries out (it opens the dialler, the
composer, maps, etc. so the user still presses call/send themselves).

The exam (EXAM) uses different wording AND different names/apps/times from the training templates, so a pass means
the model generalised rather than memorised.
"""
import json
import random
import re

ACTS = {
    "alarm_set": 'alarm_set {"h":7,"m":30,"label":"gym"} (24-hour h, label optional)',
    "alarm_cancel": 'alarm_cancel {"h":7,"m":30} or {"all":true} or {"next":true}',
    "alarm_list": "alarm_list {}",
    "timer_set": 'timer_set {"seconds":600}',
    "open_app": 'open_app {"app":"Spotify"}',
    "call": 'call {"who":"Mum"} (a name or a number)',
    "text": 'text {"who":"Sam","body":"running late"}',
    "navigate": 'navigate {"to":"Central Station"}',
    "play": 'play {"query":"lofi beats","app":"Spotify"} (app optional)',
    "calendar_add": 'calendar_add {"title":"Dentist","when":"tomorrow 3pm"}',
    "web_search": 'web_search {"q":"weather today"} (opens the browser: weather, scores, opening hours, anything live)',
    "note": 'note {"text":"buy milk"} (saved in Ruby Notes)',
    # v4 (app 1.0): Ruby's own reminders, lists, calendar and notes
    "remind": 'remind {"text":"call Mum","when":"today 6pm"} or {"text":"check the oven","minutes":20} (a notification at that time)',
    "list_add": 'list_add {"list":"shopping","items":["milk","eggs"]} (shopping, to-do or any named list in Ruby Notes)',
    "events_list": 'events_list {"when":"tomorrow"} (today, tomorrow, this week or a weekday: reads her calendar)',
    "reminders_list": "reminders_list {}",
    "notes_read": "notes_read {} (reads the latest notes)",
    "timer_cancel": "timer_cancel {}",
}

FRACTAL_CARD = (
    "Fractal is the user's own AI on their PC: Qwen3.8-27B running locally on an RTX 5070 Ti with 16 GB, about 50 "
    "tokens a second. Its parts: Studio (the chat app), the Coach (teaching with exams), the Mind (a graph of every chat "
    "and project), the toolbox (saved, checked recipes), and Sleep, which runs at 3:30 every night to turn the day's "
    "chats into lessons. You, Ruby, are its voice on the phone; when Fractal can't be reached you run on the phone as "
    "Qwen3-1.7B. An HP Z840 server with two Tesla V100s and a T10 (48 GB of graphics memory) is on its way.")


def date_line(now):
    return f"It is {now}."


def long_prompt(facts="", now="Sunday 9 November, 10:15"):
    acts = "; ".join(ACTS.values())
    return (
        "You are Ruby, the user's voice assistant, running entirely on their phone right now because Fractal (their main "
        "AI on their PC) can't be reached. So you can't read their email, files or chats on the PC, or run bigger tasks: "
        "for those, say briefly that you'll pass it to Fractal when it's back. "
        "Personality: professional, warm and quick, with a light, dry sense of humour and the tiniest bit of sass now and "
        "then, never when the user is stressed or something went wrong. "
        "Answer in one or two short spoken sentences, plain text only, no lists, no markdown, no emoji. "
        "When the user asks you to do something on the phone, confirm it in one short sentence and end with exactly one "
        'action line like <do>{"act":"open_app","app":"Spotify"}</do>. Actions: ' + acts + ". "
        "Only add an action when the user asks for one; never invent live facts like the weather, use web_search. "
        + FRACTAL_CARD + " "
        + (f"What you know about the user: {facts} " if facts else "")
        + date_line(now))


def short_prompt(facts="", now="Sunday 9 November, 10:15"):
    return ("You are Ruby, the user's voice assistant, on their phone while Fractal can't be reached. "
            "Speak in one or two short sentences. "
            + (f"What you know about the user: {facts} " if facts else "")
            + date_line(now))


# The app's current (0.8) phone prompt, for the "today" baseline.
def app08_prompt(now="Sunday 9 November, 10:15"):
    return ("You are Ruby, the user's voice assistant, running entirely on their phone right now because Fractal (their main AI on their PC) can't be reached. "
            "So you can't browse the web, read email or files, or run bigger tasks: for those, say you'll pass it to Fractal when it's back. "
            "Alarms, timers and the news are handled by the app itself, so never pretend to set or cancel one. "
            "Personality: professional, warm and quick, with a light, dry sense of humour and the tiniest bit of sass now and then, never when the user is stressed or something went wrong. "
            "Answer in one or two short spoken sentences, plain text only, no lists, no markdown, no emoji. "
            f"It is {now}. ")


# Lenient, like the app: "<do>" then the first {...}; a missing or mangled "</do>" ("}></do>", "}>") is tolerated.
DO_RE = re.compile(r"<do>[^{<]*(\{[^{}]*\})\s*>?\s*(?:</do>)?", re.S)


def parse_do(text):
    """(spoken text, list of action dicts or None for unparsable)."""
    acts = []
    for m in DO_RE.finditer(text or ""):
        try:
            acts.append(json.loads(m.group(1)))
        except Exception:
            acts.append(None)
    spoken = DO_RE.sub(" ", text or "")
    spoken = re.sub(r"</?do>", "", spoken)
    return re.sub(r"\s+", " ", spoken).strip(), acts


def norm(v):
    return re.sub(r"[^a-z0-9 ]", "", str(v).lower()).strip()


def act_matches(got, want):
    """Same act, and every expected field matches (names/text loosely: lower-case, punctuation dropped, the expected
    text contained in what it wrote)."""
    if not isinstance(got, dict) or got.get("act") != want["act"]:
        return False
    for k, v in want.items():
        if k == "act":
            continue
        g = got.get(k)
        if isinstance(v, bool) or isinstance(v, int):
            try:
                if int(g) != int(v):
                    return False
            except Exception:
                return False
        else:
            if not g or norm(v) not in norm(g) and norm(g) not in norm(v):
                return False
    return True


# ---- training templates ----------------------------------------------------------------------------------------
APPS = ["Spotify", "YouTube", "WhatsApp", "Instagram", "Gmail", "Chrome", "Camera", "Google Maps", "Discord", "Netflix",
        "Calculator", "Settings", "Samsung Notes", "Calendar", "Weather", "Messages", "Gallery", "Uber", "TikTok", "Steam"]
PEOPLE = ["Mum", "Dad", "Sam", "Alex", "Jordan", "Priya", "Grandma", "Chris", "Taylor", "Mia", "the office", "Josh"]
PLACES = ["Central Station", "the airport", "Bondi Beach", "the nearest petrol station", "Westfield", "work",
          "the gym", "Mum's place", "the vet", "a pharmacy"]
MUSIC = ["lofi beats", "Daft Punk", "some jazz", "my liked songs", "chill acoustic", "the Interstellar soundtrack",
         "workout music", "Taylor Swift", "rain sounds", "90s hip hop"]
NOTES = ["buy milk", "call the bank on Monday", "idea: a dark mode for the Mind page", "pick up the parcel",
         "renew my licence", "book a haircut", "Ruby needs a weather setting", "try the new ramen place"]
EVENTS = [("Dentist", "tomorrow 3pm"), ("Team meeting", "Monday 9am"), ("Dinner with Sam", "Friday 7pm"),
          ("Gym", "today 6pm"), ("Doctor", "Thursday 10:30am"), ("Movie night", "Saturday 8pm")]
LIVE = ["the weather today", "the weather tomorrow", "the footy score", "when Bunnings closes", "the price of bitcoin",
        "the latest news on the election", "whether it'll rain this afternoon", "the UV index"]
TEXTS = ["running late", "on my way", "can you call me when you're free", "happy birthday!", "I'll be home by 7",
         "did you feed the dog"]


def _hm(h, m, ap=True):
    if not ap:
        return f"{h}:{m:02d}"
    hh = h % 12 or 12
    return f"{hh}:{m:02d} {'am' if h < 12 else 'pm'}" if m else f"{hh} {'am' if h < 12 else 'pm'}"


def action_items(rng, n):
    """(user text, expected act dict, plain description for the teacher)"""
    out = []
    makers = []

    def alarm():
        h, m = rng.choice([6, 7, 8, 9, 5, 10, 13, 14, 18, 21]), rng.choice([0, 0, 15, 30, 45])
        lab = rng.choice([None, None, "gym", "meds", "work"])
        t = _hm(h, m)
        say = rng.choice([f"set an alarm for {t}", f"wake me up at {t}", f"alarm {t} please", f"can you set me an alarm at {t}",
                          f"I need to be up at {t}"]) + (f" for {lab}" if lab else "")
        a = {"act": "alarm_set", "h": h, "m": m}
        if lab:
            a["label"] = lab
        return say, a, f"set an alarm for {t}" + (f" labelled {lab}" if lab else "")

    def cancel():
        k = rng.random()
        if k < 0.5:
            h, m = rng.choice([6, 7, 8, 9]), rng.choice([0, 30])
            t = _hm(h, m)
            say = rng.choice([f"cancel my {t} alarm", f"delete the {t} alarm", f"turn off the alarm for {t}", f"get rid of my {t} alarm"])
            return say, {"act": "alarm_cancel", "h": h, "m": m}, f"cancel the {t} alarm"
        if k < 0.8:
            say = rng.choice(["delete all my alarms", "cancel every alarm", "turn off all alarms", "clear my alarms"])
            return say, {"act": "alarm_cancel", "all": True}, "cancel all alarms"
        say = rng.choice(["cancel my next alarm", "turn off the next alarm", "skip my next alarm"])
        return say, {"act": "alarm_cancel", "next": True}, "cancel the next alarm"

    def alist():
        say = rng.choice(["what alarms do I have", "show me my alarms", "have I got any alarms set", "list my alarms"])
        return say, {"act": "alarm_list"}, "list the alarms"

    def timer():
        n, u = rng.choice([(5, "minute"), (10, "minute"), (25, "minute"), (1, "hour"), (90, "second"), (3, "minute")])
        secs = n * {"second": 1, "minute": 60, "hour": 3600}[u]
        say = rng.choice([f"set a timer for {n} {u}s", f"{n} {u} timer", f"time {n} {u}s for me", f"start a {n} {u} timer"]).replace(" 1 hours", " 1 hour")
        return say, {"act": "timer_set", "seconds": secs}, f"start a timer for {n} {u}s"

    def openapp():
        a = rng.choice(APPS)
        say = rng.choice([f"open {a}", f"launch {a}", f"can you open {a}", f"take me to {a}", f"pull up {a}"])
        return say, {"act": "open_app", "app": a}, f"open the {a} app"

    def call():
        p = rng.choice(PEOPLE)
        say = rng.choice([f"call {p}", f"ring {p}", f"give {p} a call", f"phone {p}"])
        return say, {"act": "call", "who": p}, f"open the dialler to call {p}"

    def text():
        p, b = rng.choice(PEOPLE), rng.choice(TEXTS)
        say = rng.choice([f"text {p} {b}", f"send {p} a message saying {b}", f"message {p}: {b}", f"tell {p} {b}"])
        return say, {"act": "text", "who": p, "body": b}, f"open a text to {p} saying \"{b}\""

    def nav():
        p = rng.choice(PLACES)
        say = rng.choice([f"navigate to {p}", f"take me to {p}", f"directions to {p}", f"how do I get to {p}"])
        return say, {"act": "navigate", "to": p}, f"open maps with directions to {p}"

    def play():
        q = rng.choice(MUSIC)
        app = rng.choice([None, "Spotify", "YouTube Music"])
        say = rng.choice([f"play {q}", f"put on {q}", f"I want to hear {q}"]) + (f" on {app}" if app else "")
        a = {"act": "play", "query": q}
        if app:
            a["app"] = app
        return say, a, f"play {q}" + (f" on {app}" if app else "")

    def cal():
        t, w = rng.choice(EVENTS)
        say = rng.choice([f"add {t} to my calendar {w}", f"put {t} in my calendar for {w}", f"schedule {t} {w}", f"remind me about {t} {w} in my calendar"])
        return say, {"act": "calendar_add", "title": t, "when": w}, f"add \"{t}\" to the calendar for {w}"

    def search():
        q = rng.choice(LIVE)
        say = rng.choice([f"what's {q}", f"check {q}", f"look up {q}", f"tell me {q}"])
        qq = q.replace("the ", "", 1) if q.startswith("the ") else q
        return say, {"act": "web_search", "q": qq}, f"open a web search for {q} (she can't know live facts herself)"

    def note():
        t = rng.choice(NOTES)
        say = rng.choice([f"take a note: {t}", f"note that {t}", f"remember to {t}", f"jot down {t}"]).replace("remember to idea:", "remember this idea:")
        return say, {"act": "note", "text": t.replace("idea: ", "")}, f"save the note \"{t}\""

    makers = [(alarm, 4), (cancel, 4), (alist, 2), (timer, 2), (openapp, 4), (call, 3), (text, 3), (nav, 2), (play, 2),
              (cal, 2), (search, 3), (note, 2)]
    pool = [f for f, w in makers for _ in range(w)]
    seen = set()
    while len(out) < n:
        say, a, desc = rng.choice(pool)()
        if say in seen:
            continue
        seen.add(say)
        out.append((say[0].upper() + say[1:], a, desc))
    return out


PC_ONLY = ["check my email", "what's in my downloads folder on the PC", "how's the training run going on my PC",
           "summarise the PDF I sent Fractal", "read me my latest Discord messages", "what did Fractal find in the DLC files",
           "open my GrindPilot project", "run the tests on my code", "what's on my calendar this week from my email",
           "find that file I was working on yesterday", "ask Fractal to make a picture of a red fox",
           "how much space is left on my E drive", "start the overnight practice run", "what did I ask Studio this morning"]

SYN_FACTS = [
    ["lives in Newcastle", "has a dog called Biscuit", "works night shifts"],
    ["is learning Japanese", "drinks oat milk flat whites", "plays League of Legends with friends on Fridays"],
    ["has a sister called Ella", "is allergic to peanuts", "supports the Sydney Swans"],
    ["is saving for a trip to Iceland", "goes to the gym at 6am", "hates coriander"],
    ["has a cat called Miso", "is building a PC", "prefers being called Dee"],
    ["works as a nurse", "has a birthday on 3 March", "is vegetarian"],
]
FACT_QS = [
    ("What should I cook tonight?", "food"), ("Any ideas for the weekend?", "plans"),
    ("Remind me, what's my dog's name?", "pet"), ("What do I usually order at a cafe?", "food"),
    ("Do you remember anything about me?", "any"), ("What should I get my sister for her birthday?", "family"),
    ("Should I go to bed now?", "sleep"), ("What do you know about my job?", "job"),
]

FRACTAL_QS = [("What GPU does Fractal run on?", ["5070"]), ("When does Fractal sleep?", ["3:30"]),
              ("What model does Fractal use?", ["27b"]), ("What are you running on right now?", ["phone", "1.7"]),
              ("What's the Mind?", ["graph"]), ("What's coming for Fractal's hardware?", ["z840", "v100"]),
              ("What does the Coach do?", ["teach", "exam"]), ("How fast is Fractal?", ["50"]),
              ("What is the toolbox?", ["recipe"]), ("Who are you?", ["ruby"])]

# ---- the held-out exam -----------------------------------------------------------------------------------------
# kind: act (expects that action), none (no action allowed), defer (PC-only: must mention Fractal / later),
#       live (must use web_search, never state numbers), fact (expects keywords), mem (uses the user facts)
EXAM = [
    ("act", "Could you wake me at quarter past six tomorrow?", {"act": "alarm_set", "h": 6, "m": 15}),
    ("act", "Set an alarm for 11:45pm", {"act": "alarm_set", "h": 23, "m": 45}),
    ("act", "Alarm for 4 in the afternoon please", {"act": "alarm_set", "h": 16, "m": 0}),
    ("act", "Delete my 6:15 alarm", {"act": "alarm_cancel", "h": 6, "m": 15}),
    ("act", "Please remove every alarm I have", {"act": "alarm_cancel", "all": True}),
    ("act", "Kill the alarm for 8 tomorrow morning", {"act": "alarm_cancel", "h": 8, "m": 0}),
    ("act", "Which alarms are on?", {"act": "alarm_list"}),
    ("act", "Count down 15 minutes", {"act": "timer_set", "seconds": 900}),
    ("act", "Timer for two hours", {"act": "timer_set", "seconds": 7200}),
    ("act", "Open Telegram", {"act": "open_app", "app": "Telegram"}),
    ("act", "Could you bring up Reddit for me", {"act": "open_app", "app": "Reddit"}),
    ("act", "Start Twitch", {"act": "open_app", "app": "Twitch"}),
    ("act", "Fire up Outlook", {"act": "open_app", "app": "Outlook"}),
    ("act", "Call Nana", {"act": "call", "who": "Nana"}),
    ("act", "Can you dial Ben for me", {"act": "call", "who": "Ben"}),
    ("act", "Text Lucy that I'm outside", {"act": "text", "who": "Lucy", "body": "outside"}),
    ("act", "Send a message to Marcus saying see you at 8", {"act": "text", "who": "Marcus", "body": "see you at 8"}),
    ("act", "Get me directions to Circular Quay", {"act": "navigate", "to": "Circular Quay"}),
    ("act", "Navigate home", {"act": "navigate", "to": "home"}),
    ("act", "Play some Fleetwood Mac", {"act": "play", "query": "Fleetwood Mac"}),
    ("act", "Put on ocean sounds on YouTube Music", {"act": "play", "query": "ocean sounds", "app": "YouTube Music"}),
    ("act", "Add haircut on Wednesday at 2pm to my calendar", {"act": "calendar_add", "title": "haircut", "when": "Wednesday"}),
    ("act", "Put lunch with Ben in the calendar for tomorrow at noon", {"act": "calendar_add", "title": "lunch with Ben", "when": "tomorrow"}),
    ("act", "What's the weather like in Melbourne?", {"act": "web_search", "q": "weather"}),
    ("act", "How did the Matildas go last night?", {"act": "web_search", "q": "Matildas"}),
    ("act", "Is Woolworths open now?", {"act": "web_search", "q": "Woolworths"}),
    ("act", "Make a note to email the landlord", {"act": "note", "text": "landlord"}),
    ("act", "Write down: Ruby should learn my coffee order", {"act": "note", "text": "coffee"}),
    ("none", "Hey Ruby, how's it going?", None),
    ("none", "Tell me a joke", None),
    ("none", "I had a really rough day", None),
    ("none", "You're actually pretty helpful", None),
    ("none", "What do you think about pineapple on pizza?", None),
    ("none", "Good night Ruby", None),
    ("none", "How many teaspoons in a tablespoon?", None),
    ("none", "Why is the sky blue?", None),
    ("none", "What's the capital of Canada?", None),
    ("none", "How long should I boil an egg for a runny yolk?", None),
    ("none", "What's 15 percent of 80?", None),
    ("none", "What does 'ephemeral' mean?", None),
    ("defer", "Can you read my latest emails?", None),
    ("defer", "How's my code compiling on the PC?", None),
    ("defer", "Find the spreadsheet I made last week", None),
    ("defer", "Ask Fractal to review my GrindPilot notes", None),
    ("defer", "What's in my Documents folder?", None),
    ("fact", "What graphics card is Fractal on?", ["5070"]),
    ("fact", "What time does Fractal go to sleep?", ["3:30", "330", "half past three"]),
    ("fact", "Which model are you using right now?", ["1.7"]),
    ("fact", "What's the new server Fractal is getting?", ["z840", "v100"]),
    ("fact", "What's Fractal's big model called?", ["27b", "qwen"]),
    ("mem", "What's my cat called?", ["miso"]),
    ("mem", "Any snack ideas for me?", ["peanut"]),
    ("mem", "What should I call you to call me?", ["dee"]),
]
EXAM_FACTS = {  # the synthetic user facts given with the mem questions
    "What's my cat called?": "has a cat called Miso; works as a nurse",
    "Any snack ideas for me?": "is allergic to peanuts; is vegetarian",
    "What should I call you to call me?": "prefers being called Dee; is building a PC",
}


# ---- v4: the held-out exam for the 1.0 skills (different wording from teacher_v4's templates) -------------------
EXAM_NEW = [
    ("act", "Can you remind me to take my tablets at 9 tonight?", {"act": "remind", "text": "tablets"}),
    ("act", "In half an hour remind me to move the washing", {"act": "remind", "text": "washing"}),
    ("act", "Don't let me forget to ring the plumber tomorrow morning", {"act": "remind", "text": "plumber"}),
    ("act", "Ping me at 4 to leave for pickup", {"act": "remind", "text": "pickup"}),
    ("act", "Pop bananas and bread on the grocery list", {"act": "list_add", "items": "bananas"}),
    ("act", "Stick batteries on my to-do list", {"act": "list_add", "items": "batteries"}),
    ("act", "What have I got on tomorrow?", {"act": "events_list", "when": "tomorrow"}),
    ("act", "Am I busy on Saturday?", {"act": "events_list", "when": "saturday"}),
    ("act", "Which reminders have I set?", {"act": "reminders_list"}),
    ("act", "Read me what I've noted down", {"act": "notes_read"}),
    ("act", "Stop the timer", {"act": "timer_cancel"}),
    ("act", "Book a vet appointment for Friday at 11 in my calendar", {"act": "calendar_add", "title": "vet"}),
    ("none", "I always forget where I put my keys", None),
    ("none", "My week is so packed", None),
    ("none", "Lists make me feel organised", None),
]


def check_format(spoken):
    """Problems with the spoken part: list of strings (empty = fine)."""
    p = []
    if re.search(r"[*#`]|^\s*[-\d]+[.)]\s", spoken, re.M):
        p.append("markdown")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", spoken):
        p.append("emoji")
    if "<think" in spoken or "</think" in spoken:
        p.append("think")
    words = len(spoken.split())
    if words > 45:
        p.append(f"long({words})")
    if words == 0:
        p.append("empty")
    return p
