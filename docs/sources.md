# Sources

Modern Japanese text that may be shown with credit, found, sampled and measured on 5 December 2026 for the Library. Where each source is, its licence, how to fetch it and how it was cleaned. What the samples hold and what learners can read in them is under Findings in `docs/status.md`. Licences were read at each source. Samples go to `data/corpora/` (gitignored); a fresh container fetches them again. The scripts used were exploratory and are not kept.

Fetching through the session's proxy: public GitHub repositories clone anonymously, but their Git LFS files do not come with them (`media.githubusercontent.com/media/OWNER/REPO/BRANCH/PATH` serves those); Hugging Face, GitLab, Aozora Bunko and the Diet API answer directly; 政府広報オンライン refuses requests without a browser's User-Agent.

Before a source is cleaned again, `uv run python -m pipeline.reads_wrong` lists its texts learners said read wrong (`docs/reading.md`): each is a sign of what the cleaning missed.

## Free to show with credit

| Source | What | Licence and conditions | Where |
|---|---|---|---|
| YODAS (Japanese) | Captions of YouTube videos their creators licensed CC BY: 14,558 tracks written by people (`ja000`), 18,225 automatic (`ja100`), with audio | CC BY 3.0, credit the creator | Hugging Face `espnet/yodas2` (now served as `espnet/yodas2.1`): `data/ja000/text/NNNNNNNN.json`, 211 files, about 100 MB; `ja100` 303 files, 236 MB; `duration/` beside them. Each file is a list of `{audio_id, text: {segment id: caption}}` |
| RealPersonaChat | 13,583 text chats between strangers, 2022, 408,619 messages; mostly です/ます, very current (アマプラ, ネトフリ, リアタイ) | CC BY-SA 4.0; do not try to identify or impersonate speakers | `git clone https://github.com/nu-dialogue/real-persona-chat`, `real_persona_chat/dialogues/*.json`. Names are masked as `<CA>` |
| Multi-Relational Multi-Party Chat | 960 three-person text chats: 477 among strangers, 483 with two family members and a stranger; about 100,000 messages | CC BY-SA 4.0; same conditions | `git clone https://github.com/nu-dialogue/multi-relational-multi-party-chat-corpus`, `multi_relational_multi_party_chat_corpus/dialogues/{A_first_time,B_family}/*.json` |
| JMultiWOZ | 4,246 travel booking dialogues (hotels, taxis), keigo | CC BY-SA 4.0 | `git clone https://github.com/nu-dialogue/jmultiwoz`, unzip `dataset/JMultiWOZ_1.0.zip`, `dialogues.json` |
| JMRD | 5,075 movie recommendation chats by crowdworkers, mostly read-out facts; left out of the library (`docs/reading.md`) | CC BY-SA 4.0 | `git clone https://github.com/ku-nlp/JMRD`, `data/{train,valid,test}.json` |
| Rosebleu | Scripts of 10 visual-novel games, about 5 million characters: narration and character speech, voices exaggerated | Apache 2.0, (C)Rosebleu; files ending in `h` are adult scenes (70 of 1,805) | `git clone https://gitlab.com/open_contents_datasets/Rosebleu`, one JSONL per scene: `{index, speaker, utterance}` |
| おーぷん2ちゃんねる対話コーパス | 8.15 million reply chains (two or three posts) from three boards to July 2019: なんでも実況 5.95 M, ニュー速VIP 1.98 M, ニュース速報+ 0.22 M; net-speak, much of it なんJ語 | Apache 2.0 on the repository; accepted by the owner (5 December) | `https://github.com/1never/open2ch-dialogue-corpus`; `corpus.zip` (534 MB, LFS, sha256 `74cc746f6a2b49c9ab1ba4e5decdda99346a050fdb7309a60c7a78e1ad151c56`) from `media.githubusercontent.com`. TSV, one chain per line, posts tab-separated, line breaks as `__BR__` |
| Japanese Wikipedia | About 1.4 million articles | CC BY-SA 4.0 | Hugging Face `wikimedia/wikipedia`, `20231101.ja/train-000NN-of-00015.parquet` (176 to 611 MB each; shard 14 holds 92,631 articles) |
| 政府広報オンライン | Plain articles on everyday life (air conditioners, land scams, disaster fuel) | PDL 1.0 (`/tos/`): credit as 出典：政府広報オンライン「page title」 with a link to the page; an edited version must say it was edited and by whom | Sitemap `https://www.gov-online.go.jp/sitemap_gov-online_go_jp.xml`; `/useful/article/YYYYMM/N.html` redirects to `/article/YYYYMM/entry-NNNNN.html` (follow redirects); `/ext/` addresses are dead. Text is in `<main>`, with share and print links and tags to strip |
| Diet records | Every speech in both houses and their committees; 118,566 in 2025 | Copyright Act art. 40: free to use, except a collection of one speaker's speeches | `https://kokkai.ndl.go.jp/api/speech?from=YYYY-MM-DD&until=YYYY-MM-DD&maximumRecords=100&startRecord=N&recordPacking=json`. `speechOrder` 0 is the attendance list; a speech begins ○ and the speaker's name |
| Aozora Bunko, modern works | 488 works released by their owners; of the 265 whose text Aozora hosts, 196 are CC BY and 6 BY-SA (translations by 奥増夫 and 大久保ゆう, essays by 富田倫生) | Each work's licence is in its colophon | Catalogue `https://www.aozora.gr.jp/index_pages/list_person_all_extended_utf8.zip` (作品著作権フラグ あり); HTML mostly Shift_JIS, text in `div.main_text`, readings in `<rt>` |
| ブラックジャックによろしく (2002–06) | Manga, 13 volumes | Free for any use, commercial included, with the author's name (佐藤秀峰, 2012) | Not fetched: the text is in images |

In the library since 24 December 2026, besides the two chat corpora: Rosebleu, and three found that day.

| Source | What | Licence and conditions | Where |
|---|---|---|---|
| Business Scene Dialogue | 808 conversations at work, 24,171 lines, with English by human translators; 393 (12,106 lines) were written in Japanese, and only those are used: the rest is Japanese translated from English | CC BY-NC-SA 4.0 | `git clone https://github.com/tsuruoka-lab/BSD`, `{train,dev,test}.json`; `original_language` says which |
| OpenMantra | A chapter each of five manga, 214 pages, about 1,590 balloons, with English and Chinese by professional translators; the balloons say no speaker | CC BY-NC 4.0 | `git clone https://github.com/mantra-inc/open-mantra-dataset`, `annotation.json` (the pictures are the rest of it, and are not fetched) |
| SCP Foundation Japan | 2,363 short stories (Tales-JP, 28 December 2026) by the wiki's members: well written, modern, often dark, the hardest source beside the encyclopedia | CC BY-SA 3.0; credit the story, its author and its page | `https://scp-jp.wikidot.com/foundation-tales-jp` lists them by author; `uv run python -m pipeline.stories` fetches a page a second or slower. A story's Japanese is kept in `content/ja/texts/scp/` from when it is translated, since pages change. `yuiseki/scp-jp-plain` on Hugging Face has only the first 999 reports, without authors |

How hard they are, for a learner who knows the 1,650 commonest words of the library (about six months) and all the grammar, on samples: words known 84% in RealPersonaChat, 77% in the three-person chats, 72% in small talk at work and 67% in other talk there, 55% to 77% in the manga, 57% to 73% in the visual novels (Stellar Theater the easiest, Endless Dungeon the hardest), 53% in the SCP stories; texts with a stretch of three sentences: all chats and manga, 45% at work, 11% to 44% of scenes, 42% of stories, the short ones.

## With conditions

NC matters only if the app ever charges or shows ads; ND allows showing a text whole or in part, unaltered, with readings and colour over it, but not publishing our translation of it.

| Source | What | Licence | Where |
|---|---|---|---|
| 名大会話コーパス | 129 recorded conversations among friends and family, about 100 hours, 2001–03; partly Aichi dialect (ほいでさあ) | CC BY-NC-ND 4.0 | `https://mmsrv.ninjal.ac.jp/nucc/nucc.zip` (2 MB). Header lines start with ＠; speakers as `F107：`; backchannels in （）; ＜笑い＞; ＊＊＊ for anonymised names |
| livedoor news corpus | 7,367 articles from 2012 in 9 sections (gadgets, beauty, gossip, sport, film) | CC BY-ND 2.1 JP; credit per section in each `LICENSE.txt` | `https://www.rondhuit.com/download/ldcc-20140209.tar.gz` (8.5 MB): line 1 the URL, line 2 the date, then title and body |
| Aozora Bunko, modern works | 42 works BY-NC-ND (片岡義男, 14 novels and collections; short fiction by 円城塔, 福永信, 澤西祐典), 15 BY-ND, 6 BY-NC | As stated in each colophon | As above |

## Not usable

NHK News Web Easy, web novels (なろう, カクヨム), manga in general, subtitles, song lyrics, social media posts, and corpora licensed for research only (CEJC, CSJ, BCCWJ, ReazonSpeech, J-CHAT). Japanese Daily Dialogue (CC BY-NC-ND) and TED translations (CC BY-NC-ND, and not Japanese speech) were set aside.

## Cleaning

- **YouTube.** Leave out the automatic captions: no punctuation, many errors (keep them for their audio later). Of the tracks written by people, drop those under 300 characters or under 70% Japanese (5,875), then two kinds that are not people talking:
  - Split by machine from a pasted script (2,084; synthetic-voice gossip and politics articles, translations, garbled transcripts): at least 70% of lines have a space between two Japanese characters, and at least 17% start with a hiragana other than the usual spoken openers (え あ う お ね は じゃ で そ ま こ い). On 40 tracks labelled by hand this took all 13 such tracks and none of the 26 of real speech; a fresh check of 12 flagged tracks found one false positive, a children's video written in spaced hiragana on purpose.
  - Long unpunctuated runs (44, garbled): lines of 40 characters or more on average, with fewer than 3 marks (。、！？!?…ｗw) per 1,000 characters.

  6,555 tracks remain, 14.4 million characters. A few percent of what remains is still garbled or translated (two of 12 in a check).
- **open2ch.** For the measurements in Findings, the corpus's own word filter (`cleaning.py`, `data/ng_words.txt`, 333 words matched anywhere, so it also catches innocent words through 漏 and 痴) dropped 22% to 36% of chains by board, and a stricter list for a teenage learner added ピンサロ, 死ね, 殺す, 殺せ, ちんこ, チンコ, ちんぽ, チンポ, レイプ, ソープ, デリヘル, 売春 and 自殺; 127,376 of 180,000 sampled chains remained. The corpus's own filter stays, to leave out sexual content where it is cheap to find (the owner, 5 December); the stricter list does not, since rough language is no reason to leave a text out. No model reads chains to judge them.
- **Rosebleu.** The files ending in `h`, its adult scenes, are left out (the owner, 5 December). A few more are not marked, or marked with a capital `H`, so a scene with a sexual word, or several suggestive ones, is left out too (`pipeline/novels.py`, 24 December), and one its translator finds sexual (`content/ja/texts/left-out.txt`). Scenes under 10 lines go too, and scenes a later game repeats from the one before it. Of 1,805 files, 72 are marked adult and 1,430 scenes are read, 3.4 million characters, before the translators' list.
- **SCP Foundation Japan.** The story without the page around it (rating, licence box, footnotes, tables), cut into sentences outside quotation marks; left out under 10 sentences, over 10,000 characters, or with an adult warning or sexual words.
- **名大会話コーパス.** Strip the header lines, speaker codes, （）, ＜＞ and lines with no Japanese.
- **Wikipedia.** Keep lines with 。 and at least 40 characters; drop articles left with under 300 characters.
- **Diet records.** Drop the attendance lists and speeches under 80 characters (procedure: 御異議ないと認めます).
