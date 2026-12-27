# Proposal: lessons before reviews

Draft with the owner, 27 December 2026, as it went to the review. What was built is in `docs/lessons-first.md`.
Code read at fb62869. The owner's own words are in quotes.

## What happened

The owner, on their own account, got a review card for て (`te.and`): 今日はいつもと違って見えるね。, "You look different today."
"this sentence is a bit difficult isnt it.. i havent learned that phrase yet." Asked whether they had seen the て lesson:
"probably not. as id have to get through the billions of reviews to see the lessons right?"

## The problem

All 272 grammar items have a lesson, and the app hides the ones an importing learner needs most.

1. `Today.svelte` opens New only when no reviews are left, and up to 200 reviews are asked a day (`review_cap`). v1 says each step can be started alone.
2. The Renshuu import emits `Introduced(item, "import")`, so imported grammar is never new and its lesson never comes up under New. `renshuu-grammar.tsv` credits `te.and` for "Adjectives, linking" (安くて).
3. A failed review re-teaches an imported item only after 8 lapses (`lapses_before_suspension`), and a fail on an overdue card is no lapse. Grammar ticked by hand is re-taught after a failed first review (014).
4. The Dictionary is not built, so no lesson can be opened by choice.
5. Once a grammar card has graduated, it says "Pass if you understood the whole sentence", though 004 grades a grammar use by its key point, and the form is no longer marked. A ticked item starts out graduated, and an imported one is as soon as its history shows a pass on a later day.

## What we would change

A. **Lessons first.** A grammar item credited by an import or by hand shows its lesson once before its first review here, about three a day, ahead of the reviews. Its card waits until then. The learner can skip a lesson they know. The history from the import is kept.
B. **Any step, any time.** New and Reading can be opened with reviews left. Continue still runs the steps in order.
C. **Fair grammar cards.** A grammar card always marks the form and asks what the marked part does.
D. **Order within the reviews.** Grammar first, easily confused points next to each other (に and で), then words. Still one Continue and no decks.

After that, the Dictionary's grammar list, so that any lesson can be opened.

## What we already doubt

- About 50 items at three a day is over two weeks. What do their cards, and the grammar that builds on them, do meanwhile?
- C stops asking whether the sentence was understood. The project's hardest problem is telling understanding from guessing (`docs/understanding.md`).
- て has about 30 sentences that count as certain, nearly all from two labelled sets. Easy to learn by heart.
- D rests on judgement. Studies favour blocks for words (g = -0.39 for mixing) and mixing for grammar over several sessions, but none mixes word cards with grammar cards.
- The mapping of "Adjectives, linking" to `te.and` may simply be wrong.
