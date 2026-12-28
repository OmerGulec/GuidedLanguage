# Choosing the texts to translate

28 December 2026. How `content/ja/texts/chosen.txt` was made; what came out is in `docs/translations.md`, The chosen texts. Rough scripts, run once in the cloud, with its paths: they live in `/tmp/w`, and read the pack, the sources and the N2 list kept in the project's shared folder.

They made the first choice, for words alone. In this order, from `server/`:

1. `load.py PACK old.pkl`: the pack as arrays.
2. `scp.py`: every fetched SCP story analysed as the build does it, which takes two minutes where a build takes twenty.
3. `model.py`: both together. `base.py` holds the wanted words, in the order they are met.
4. `gr.py`: the sentences with each N2 and N1 grammar point, by the regular expressions of the morning's count (`grammar-n1-n2-points.py` and `grammar-levels-1.py`, in the shared folder). The settled list of `../grammar-n2-n1/` came later and was not used.
5. `greedy.py`: the choice, with the figures for going in order. `pick.py` is what it counts by.
6. `choose.py`: the first 600,000 characters of it, written to `chosen.txt`.
7. `reading.py both 60`: what a learner who does as told has read by day 650, with and without the chosen texts, by the app's rule and by a rule that looks at the words.

Then the second, which stands, for good reading as well:

1. `better.py`: how well a chat holds together, by script.
2. `state.py`: all the counting, for 2,424 chats and 390 stories and scenes, in one file, `state.pkl`, so that choosing again takes seconds. It counts as if the app taught a word's other common spellings too. `greedy3.py` is what it counts by.
3. `round.py`: keeps the stories read and kept, fills up by words, and lays out what it proposes and nobody has read. Read, write a line in `verdicts.tsv`, run it again. `round.py .4 write PATH` made `chosen.txt`.
4. `listing.py`: the list for the phone.

`verdicts.tsv`: every story and scene read, 150, with whether it stays and a line on it. `chats-read.tsv`: the chats taken out by hand. `out-before-reading.txt`: eleven stories taken out earlier.
