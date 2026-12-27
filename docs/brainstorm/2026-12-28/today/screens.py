"""Today and adding words, drawn: python3 screens.py OUT CHROMIUM. See README.md."""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

from parts import (
    ANSWERS_SAY, answer_box, band, beside, cards, choice, content, entries, facing, field, fold, frame, japanese, key,
    label, link, mark, mark_key, page, passage, said_so, search, stack, steps, tally, text, verdict,
)

HERE = Path(__file__).resolve().parent
PHONE, LAPTOP = (390, 844), (1280, 800)

# Words, meanings, accents and what is said of a wrong pick are from the project's word pages; the
# two added words are the dictionary's. The learner, their answers and amounts are made up.
ADDED = [
    dict(written="洞窟", reading="どうくつ", means="cave; cavern", note="you added this"),
    dict(written="結界", reading="けっかい", means="barrier; mystical barrier", note="you added this"),
    dict(written="廃墟", reading="はいきょ", means="ruins; remains", note="you added this"),
]
NEW = [
    *ADDED,
    dict(written="去る", reading="さる", accent=1, means="to leave, go away"),
    dict(written="揃える", reading="そろえる", accent=3, means="to get together (all that is needed); to complete (a set)"),
    dict(written="議論", reading="ぎろん", accent=1, means="argument, discussion"),
    dict(written="豊富", reading="ほうふ", accent=0, means="abundant, plentiful"),
    dict(written="引っ張る", reading="ひっぱる", accent=3, means="to pull, to tug"),
    dict(written="扱い", reading="あつかい", accent=0, means="treatment, handling"),
    dict(written="飲み会", reading="のみかい", accent=0, means="drinking party, going out for drinks"),
]
# Most pages say nothing of why a pick was wrong, so most cards say only what was picked.
MISSED = [
    dict(written="招待", reading="しょうたい", accent=1, means="invitation", answers="ooxoooxoxo",
         why="You picked <s>しょうかい</s>. 招待 asks someone to come; 紹介 tells people who someone is."),
    dict(written="諦める", reading="あきらめる", accent=4, means="to give up", answers="oxoxoxo", why="You picked <s>みとめる</s>."),
    dict(written="約束", reading="やくそく", accent=0, means="promise, plans to meet", answers="oxoooxooxo", why="You picked <s>reservation, booking</s>."),
    dict(written="数", reading="かず", accent=None, means="number, how many there are", answers="oooooxooxo",
         why="You picked <s>量</s>. 量 is how much, for water or rice. People are counted one by one, so 数."),
    dict(written="悔しい", reading="くやしい", accent=3, means="frustrating, bitterly disappointing", answers="oxooxoxoxo", why="You picked <s>かなしい</s>."),
    dict(written="困る", reading="こまる", accent=2, means="to be in trouble, not know what to do", answers="xoooxoxxxo", why="You said you guessed."),
    dict(written="意図", reading="いと", accent=1, means="intention; purpose", answers="xoxoxxoxxo", why="You said you didn't know."),
    dict(written="慣れる", reading="なれる", accent=2, means="to get used to", answers="oxooxo", why="You picked <s>to get tired, to tire</s>."),
]
LAST_MISSED = [("昨夜", "oxoxx"), ("企業", "xooxoxooox"), ("端", "ooxx"), ("貸す", "oxoooxxoxx"), ("届ける", "xoxox"), ("遠慮", "oxx")]
FADING = [("関係", "ooooxooooo"), ("覚える", "oooxoooooo"), ("準備", "oooooooo"), ("続ける", "oxooxooooo"), ("理由", "oooooxoooo"), ("比べる", "ooxoo"),
          ("経験", "oooooooooo"), ("敷く", "oxoxoo"), ("迷う", "xoooxoo"), ("予約", "oooxoooooo"), ("片付ける", "oxxoo"), ("似合う", "ooxooo")]
FIRST_WORDS = [
    dict(written="も", reading="", means="also", note="grammar"),
    dict(written="だ・じゃない・だった", reading="", means="forms of だ", note="grammar"),
    dict(written="行く", reading="いく", accent=0, means="to go"),
    dict(written="見る", reading="みる", accent=1, means="to see, to look at"),
    dict(written="人", reading="ひと", accent=0, means="person, people"),
    dict(written="今日", reading="きょう", accent=1, means="today, this day"),
    dict(written="大きい", reading="おおきい", accent=3, means="big, loud"),
    dict(written="食べる", reading="たべる", accent=2, means="to eat"),
    dict(written="水", reading="みず", accent=0, means="water"),
    dict(written="思う", reading="おもう", accent=2, means="to think, to feel"),
]
SENTENCE = "洞窟の奥に、古い結界がある。"
DATE = "Monday 28 December"
WAIT = "Each opens, with its reading and meaning, once you have answered it."

covered = lambda rows: cards([dict(written=w, answers=a) for w, a in rows], covered=True)
link_to = lambda n: f'<a href="#">{n}</a>'


def stands(words: tuple[int, int], grammar: tuple[int, int], back=None, new=None):
    """How many are known and how many are fading, and what the day has moved."""
    linked = lambda n: link_to(f"{n:,}")
    moved = [("back today", None, *map(str, back)), ("new today", None, *map(str, new))] if back else []
    return tally([("Known", "held", linked(words[0]), linked(grammar[0])), *moved, ("Fading", "fading", linked(words[1]), linked(grammar[1]))])


MORNING = stands((238, 1100), (9, 17))
EVENING = stands((436, 934), (12, 14), back=(188, 3), new=(10, 0))


def own(added: int, waiting: int):
    if added == 0:
        return stack(text("Met a word in a game, a song or a book?"), link("Add a word"), gap="tight")
    return stack(text(f"You have added {link_to(added)} words. {waiting} of them wait for the next days."), link("Add a word"), gap="tight")


def today(rows, current, standing, own, keys, after="", phone=True, tomorrow=""):
    done = [text("Done for today.", "lead", "bold")] if current is None else []
    return band("Today", DATE) + content(
        stack(
            steps(rows, current),
            *done,
            *([] if phone else [f"<div>{keys}</div>"]),
            standing,
            *([text(tomorrow)] if tomorrow else []),
            own,
            after,
        ),
        actions=keys if phone else "",
    )


def full(phone, open="New"):
    rows = [
        dict(name="Lessons", amount=3, unit="lessons"),
        dict(name="Reviews", amount=200, unit="cards"),
        dict(name="New", amount=10, unit="items"),
        dict(name="Reading", amount=191, unit="words", lists=False),
    ]
    for row in rows:
        row["open"] = not phone and row["name"] == open
    return today(rows, 0, MORNING, own(23, 2), key("Continue", "Enter"), first_of("New today", NEW, 10) if phone else "", phone)


SHOWN_ON_A_PHONE = 3


def first_of(title, rows, amount):
    """A phone's Today shows the first few of the list a laptop has beside it."""
    return stack(label(title), cards(rows[:SHOWN_ON_A_PHONE]), link(f"All {amount}"), gap="tight", wide=True)


def after_reviews():
    rows = [
        dict(name="Lessons", amount=3, unit="read", done=True),
        dict(name="Reviews", amount=200, unit="done", done=True, said=f'{link_to(31)} of them missed.'),
        dict(name="New", amount=10, unit="met", done=True),
        dict(name="Reading", amount=191, unit="words", lists=False,
             said="It starts: へえそうなんですね！でもゲームって目が疲れませんか？"),
    ]
    return today(rows, 3, EVENING, own(23, 2), key("Continue", "Enter"),
                 first_of("Missed today", MISSED, 31))


def finished(phone):
    rows = [
        dict(name="Lessons", amount=3, unit="read", done=True),
        dict(name="Reviews", amount=200, unit="done", done=True, said=f'{link_to(31)} of them missed.'),
        dict(name="New", amount=10, unit="met", done=True),
        dict(name="Reading", amount=204, unit="words read", lists=False, done=True),
    ]
    if not phone:
        rows[1]["said"] = '<a href="#" aria-current="true" style="padding: 0 0.3em; background: var(--ink); color: var(--paper); text-decoration: none">31</a> of them missed.'
    return today(rows, None, EVENING, own(23, 2), key("Read more"),
                 first_of("Missed today", MISSED, 31) if phone else "", phone,
                 tomorrow="Tomorrow: 200 reviews and 10 new.")


def beginner():
    rows = [
        dict(name="Reviews", amount=14, unit="cards"),
        dict(name="New", amount=10, unit="items"),
        dict(name="Reading", amount=104, unit="words", lists=False),
    ]
    return today(rows, 0, stands((5, 12), (1, 2)), own(0, 0), key("Continue", "Enter"), first_of("New today", FIRST_WORDS, 10))


def waiting_reviews():
    lists = stack(fold("Missed last time", "22", covered(LAST_MISSED)), fold("Fading", "166", covered(FADING)),
                  text("12 more ask you for the word itself, so they are not named here."), gap="tight", wide=True)
    return stack(stack(text(WAIT), text(ANSWERS_SAY, "small"), gap="tight"), lists, wide=True)


def reviews_to_come():
    return band("Reviews", "200 to come") + content(
        waiting_reviews(), actions=key("Back"))


def missed_today():
    return band("Missed today", "31 of 200") + content(
        stack(text(ANSWERS_SAY, "small"), cards(MISSED)), actions=key("Back"))


def words_added():
    coming = [dict(written="儚い", reading="はかない", means="fleeting, short-lived", why="A song"),
              dict(written="鎧", reading="よろい", means="armor", why="No sentence")]
    met = [
        dict(written="洞窟", reading="どうくつ", means="cave; cavern", answers="xo", why="洞窟の奥に、古い結界がある。<br>The game I'm playing"),
        dict(written="結界", reading="けっかい", means="barrier; mystical barrier", answers="o", why="洞窟の奥に、古い結界がある。<br>The game I'm playing"),
    ]
    return band("Words you added", "23") + content(
        stack(text("Three a day come first among your new words, in this order."),
              fold("To come", "2", cards(coming)), fold("Learned", "21", cards(met)), wide=True), actions=key("Back"))


said = lambda reading: japanese(reading, "title")


FOUND = [
    (None, "洞窟", "どうくつ", "cave; cavern"),
    ("fading", "奥", "おく", "the back, the inside"),
    ("held", "古い", "ふるい", "old (of things)"),
    (None, "結界", "けっかい", "(fixing) boundaries for religious practices"),
    ("held", "ある", None, "to be, to exist (of things)"),
]


def sentence_typed():
    return band("Dictionary") + content(
        stack(search("Find a word, or paste its sentence", SENTENCE), mark_key(),
              stack(text("Words in this sentence:"), entries(FOUND), gap="tight"), gap="loose"))


MEANINGS = ["(fixing) boundaries for religious practices", "prohibition (of items, people, spirits, etc.)", "fence between the inner and outer parts of a temple",
            "barrier; mystical barrier"]


def chosen(phone):
    """The word's page once Learn this is pressed: that is all it takes, and the rest is there to change."""
    word = stack(
        stack(japanese("結界", "word"), text(said("けっかい")), gap="tight"),
        stack(text("It comes tomorrow, first among your new words."), link("Don't learn this"), gap="tight"))
    meaning = choice("What it means there", [*MEANINGS, "Not sure"], 3)
    met = stack(stack(label("Your sentence"), passage("洞窟の奥に、古い", "結界", "がある。"), gap="tight"),
                field("Where it is from, if you like", "The game I'm playing"))
    inside = stack(word, meaning, met) if phone else beside(stack(word, met), meaning)
    return band("Word") + content(inside, actions=key("Back", "Esc"))


def asked():
    return band("New", "8 left", progress=60) + content(
        stack(text("What does it mean, and how is it read? Answer in your head first, then type how it is read."), japanese("結界", "word"), answer_box("How it is read", "けっかい"), gap="loose"),
        actions=key("Check", "Enter") + key("I don't know", quiet=True))


def answered():
    return band("New", "8 left", progress=60) + content(
        stack(verdict(True, "Read right. Pass if you had the meaning too."),
              stack(japanese("結界", "word"), text(said("けっかい")), text("barrier; mystical barrier", "title"), gap="tight"),
              stack(passage("洞窟の奥に、古い", "結界", "がある。"), text("The game I'm playing", "small"), gap="tight"), gap="loose"),
        actions=key("Pass", "P") + key("Fail", "F", quiet=True))


def laptop(left, right):
    return frame(facing(left, right))


def right_list(title, note, *inner):
    return band(title, note) + content(stack(*inner))


SCREENS = {
    "full": (True, lambda: frame(full(True))),
    "after-reviews": (True, lambda: frame(after_reviews())),
    "finished": (True, lambda: frame(finished(True))),
    "beginner": (True, lambda: frame(beginner())),
    "reviews": (True, lambda: frame(reviews_to_come())),
    "missed": (True, lambda: frame(missed_today())),
    "added": (True, lambda: frame(words_added())),
    "sentence": (True, lambda: frame(sentence_typed(), "Dictionary")),
    "chosen": (True, lambda: frame(chosen(True), "Dictionary")),
    "asked": (True, lambda: frame(asked())),
    "answered": (True, lambda: frame(answered())),
    "full-laptop": (False, lambda: laptop(full(False), right_list("New today", "10 items", cards(NEW)))),
    "reviews-laptop": (False, lambda: laptop(full(False, "Reviews"), right_list("Reviews", "200 to come", waiting_reviews()))),
    "finished-laptop": (False, lambda: laptop(finished(False), right_list("Missed today", "31 of 200", text(ANSWERS_SAY, "small"), cards(MISSED)))),
    "chosen-laptop": (False, lambda: frame(chosen(False), "Dictionary")),
}
# Each shot is a screen and how far down it is scrolled.
PICTURES = json.loads((HERE / "pictures.json").read_text())


def together(shots: list[Path], out: Path) -> None:
    gap = 30
    images = [Image.open(shot).convert("RGB") for shot in shots]
    sheet = Image.new("RGB", (sum(i.width for i in images) + gap * (len(images) + 1), max(i.height for i in images) + 2 * gap), "#cccccc")
    x = gap
    for image in images:
        sheet.paste(image, (x, gap))
        x += image.width + gap
    sheet.save(out, optimize=True)


def main(out: Path, chromium: str) -> None:
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    jobs = []
    for name, down in dict.fromkeys((name, down) for shots in PICTURES.values() for name, down in shots):
        phone, drawn = SCREENS[name]
        (work / f"{name}.html").write_text(page(drawn(), phone))
        width, height = PHONE if phone else LAPTOP
        # A phone scrolls what is between the bars, a laptop the page.
        scrolled = f"(document.querySelector('main').scrollTop = {down}, window.scrollTo(0, {down}))"
        jobs.append(dict(html=str(work / f"{name}.html"), png=str(work / f"{name}-{down}.png"), width=width, height=height, phone=phone, run=scrolled))
    (work / "jobs.json").write_text(json.dumps(jobs))
    subprocess.run(["node", HERE / "shot.mjs", work / "jobs.json", chromium], check=True)
    for title, shots in PICTURES.items():
        together([work / f"{name}-{down}.png" for name, down in shots], out / f"{title}.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
