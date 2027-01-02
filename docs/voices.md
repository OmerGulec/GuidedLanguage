# Voices: where the sound should come from

Status: weighed on 2 January 2027, nothing chosen. The listening test below is built and waits for the owner's ears. By the owner's word nothing may cost money, so paid voices, their free tiers and hired speakers were not looked at. None of the agents who weighed the rest can hear.

## What is needed

- **A word alone, once, for its pitch:** 6,592 words have a page.
- **Whole sentences after that, once, for their meaning.** The library has 1,044,908; 581,110 have English, and 332,495 of those keep to the 3,750 commonest words, about N5 to N3: 6.1 million characters, some 300 hours.
- **A year of one learner:** the day's reading (`docs/reading.md`) comes to 169,000 words for somebody new and 272,000 for somebody with 1,400 words. That is 15,000 to 50,000 sentences, by their length, or 17 to 27 hours.
- No model runs while the app is used, and the stick's laptop may have no internet.

## Worth hearing

| | For | Right reading and pitch | Terms once others use the app | Making it |
|---|---|---|---|---|
| **VOICEVOX,** 四国めたん | words, sentences | Takes our kana and the pitch of each phrase, and follows them directly [1]. Measured: 24 of 26 words | Credit; whoever we let reuse the sound must be bound to the voice's terms [2] | 0.4 seconds a clip; all 332,000 in about 12 hours on the PC at home [3] |
| **AivisSpeech,** コハク | words, sentences | Takes both, the pitch as a hint [4]. Measured: 23 of 26; 橋が came out flat until it was given in kana alone | ACML 1.0: free to use, no impersonation; silent on passing sound on [5] | 0.7 seconds a clip |
| **chibi-tts** (December 2026) | words, sentences | Takes both, written in kana with a mark where the pitch falls [6]. Measured: 26 of 26 | Apache 2.0, code and voices: the freest | 0.07 seconds a clip: a year in an hour, all 332,000 in 7 |
| **Tofugu's recordings** | words only | Real people, pitch not stated: a man from Tokyo, a woman from Kansai [7] | CC BY-SA 4.0, credit | About half of the N5 to N2 words; no more will come |

**Measured** on the laptop, without its graphics card: each word with が, said flat and said falling after its last sound, and whether the two end a semitone apart.

For the owner alone none of these terms matter. Whether a sentence read aloud is an adaptation is not settled. If it is, BY-SA reaches the sound, and a voice with terms of its own, such as VOICEVOX's, can't be given to others with the chats and the SCP stories.

**Whichever it is:**
- **A word is played with が after it.** Alone, a flat word and one that falls after its last sound couldn't be told apart in one small study [8]. Recordings of single words can't add が.
- **We give a word's pitch, the program doesn't guess it.** The analyser's dictionary has it for 5,785 of the 6,592 words, one for 5,001 and several for 784. The other 807 need another source.
- **The same program says words and sentences,** or a word is taught with one pitch and heard with another. In a sentence a phrase's pitch is still worked out by program: two open tools get about 86 of 100 right [9]. VOICEVOX's guess was put right by hand in 32 of the test's 55 sentences, mostly where it cuts off の or ん as a phrase of its own (イク, ンデスカ). That needs rules of ours first.
- **Every clip is measured,** and made again another way where it doesn't say the pitch it was given.
- **Our readings are spoken as they stand,** the wrong ones too: 試験に通った is read かよった (とおった), 行くのを止めさせる とめ (やめ).
- **The sound lies in one big file.** The stick gives every small file 2 MB, so a year as single files would take 30 to 100 GB, and as one file 0.4 GB; all 332,000 sentences 4.3 GB. 011 says "files named by a hash": its text is the owner's to change.
- **The pitch is drawn beside the word.** No study found has one hearing teach it.

## Fell out

- **The voices of phones, Windows and browsers.** No browser found lets us set the pitch, and we can't know what a device says. Edge's Nanami and Keita are by all signs a model on Microsoft's server [10]: that breaks the rule and needs internet. Apple forbids keeping its voices as files. If the rule is ever loosened, Edge is the one to hear.
- **Real recordings for sentences.** What may be used matches 25,500 of our sentences at most, under 8 of 100, nearly all business talk read out formally (SpeechBSD, non-commercial) [11], and none of the chats or stories.
- **YODAS.** Real talk, 4,024 hours, but the licence is what each uploader ticked, most captions are a machine's, and every clip would need English.
- **Lingua Libre and Kanji alive, for words.** Neither says whose pitch it is.
- **AivisSpeech's JVNV voices.** Their terms suit the chats best (CC BY-SA 4.0), but F1 let が drop after flat words: 20 of 26.
- **Other free programs.** Irodori, Kokoro and Qwen3-TTS say nothing of taking a pitch from us; LongTail-TTS, Sarashina2.2 and UtterTune are non-commercial; COEIROINK forbids passing sound on for reuse.

## The listening test

About half an hour, once, on the stick: `Projects\_scratch\voices-test\listening-test.html`, which isn't in the repository. The scripts that made it are in `_scratch\voices`. All three voices got the same kana and pitch, and none is named before the end. The pitch of the sentences was set by us, not by a native speaker, and not measured.

1. **Words, for pitch:** 端が (flat), 橋が (falls after し), 箸が (falls after は), 鼻が (flat), 花が (falls after な), each six times in each voice. You pick which it was from the pitch drawn.
2. **Sentences, for meaning:** 45 you have not seen, chats, stories and Tatoeba, 15 in each voice. You hear one once, without its text, and say what it means.
3. **Side by side:** ten sentences in all three, among them 寒くない？, いいじゃない。, 行きたいんだけど… and マジっすか？. You pick the one that sounds most like somebody talking.
4. **Ten words from Tofugu's man** beside the same words made, to hear what a real voice adds.

**What settles it:** a lead of 9 in part 1, of 6 in part 2, or 7 picks of 10 in part 3; less can well be chance. Different winners for words and sentences are possible, but cost the sameness above. With no clear winner the terms decide: chibi-tts, then AivisSpeech, then VOICEVOX.

## Not found out

- How often any of the three programs gets a phrase's pitch wrong, and any listening test of them on casual talk or questions.
- Whose recordings are behind AivisSpeech's base model, and behind Irodori, which taught chibi-tts.
- **Look again at Hi-Fi-CAPTAIN** (NICT): some 19,000 sentences each by a professional man and woman, said to be conversational, a year of real voices. Its page is down; search extracts give CC BY-NC-SA 4.0.
- For a lawyer, before others use the app: the question of BY-SA above.

## Sources

Read on 2 January 2027.

1. https://raw.githubusercontent.com/VOICEVOX/voicevox_engine/master/USER_GUIDE.md ; `tts_pipeline/tts_engine.py` there
2. https://voicevox.hiroshiba.jp/term/ ; for 四国めたん and ずんだもん also https://zunko.jp/con_ongen_kiyaku.html
3. https://zenn.dev/kuronekoserver/articles/d63fc8c71c44e3 (one volunteer's table, the same graphics card)
4. https://raw.githubusercontent.com/Aivis-Project/AivisSpeech-Engine/master/voicevox_engine/tts_pipeline/style_bert_vits2_tts_engine.py ; https://raw.githubusercontent.com/litagin02/Style-Bert-VITS2/master/docs/CHANGELOG.md
5. https://github.com/Aivis-Project/ACML/blob/master/ACML-1.0.md ; JVNV: https://huggingface.co/litagin/style_bert_vits2_jvnv
6. https://raw.githubusercontent.com/simulacra-inc/chibi-runtime/main/README.md ; https://huggingface.co/simulacra-inc/chibi-tts
7. https://github.com/tofugu/japanese-vocabulary-pronunciation-audio
8. https://journals.ku.edu/kwpl/article/view/17362 (others call the likeness incomplete)
9. https://nyosegawa.com/posts/chibi-tts-and-chibi-yomi/ (chibi-yomi and Haqumei, on sentences read out)
10. https://learn.microsoft.com/en-us/legal/microsoft-edge/privacy (it says that this depends on the voice)
11. https://github.com/ku-nlp/speechBSD ; https://ar5iv.labs.arxiv.org/html/2305.09210 ; https://tatoeba.org/en/audio/index
