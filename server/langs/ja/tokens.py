from dataclasses import dataclass

NOUN = "名詞"
PRONOUN = "代名詞"
VERB = "動詞"
ADJECTIVE = "形容詞"
ADJECTIVAL_NOUN = "形状詞"
ADVERB = "副詞"
ADNOMINAL = "連体詞"
CONJUNCTION = "接続詞"
INTERJECTION = "感動詞"
PREFIX = "接頭辞"
SUFFIX = "接尾辞"
PARTICLE = "助詞"
SYMBOL = "補助記号"
SPACE = "空白"
WORDS = frozenset(
    {
        NOUN,
        PRONOUN,
        VERB,
        ADJECTIVE,
        ADJECTIVAL_NOUN,
        ADVERB,
        ADNOMINAL,
        CONJUNCTION,
        INTERJECTION,
        PREFIX,
        SUFFIX,
    }
)
COMMON_NOUN = "普通名詞"
PROPER_NOUN = "固有名詞"
NUMBER = "数詞"
LOWER_ICHIDAN = "下一段"
CLASSICAL = "文語"
# Names and numbers never count as unknown (013), so they produce no occurrence.
FREE_SUBTYPES = frozenset({PROPER_NOUN, NUMBER})


@dataclass(frozen=True, slots=True)
class Token:
    surface: str
    lemma: str
    base: str
    # The dictionary form's reading, and the reading of the dictionary form as written here.
    # They differ for a potential verb (会える under 会う) or a variant reading (いい under 良い).
    reading: str
    written_reading: str
    surface_reading: str
    part_of_speech: str
    subtype: str
    # How the word inflects (五段-カ行, 形容詞) and the form it is in here (連用形-一般).
    conjugation: str
    inflection: str
    start: int
    end: int
    # Whether it is a noun that also stands alone in a clause, as words of time do (今日, すべて).
    adverbial: bool = False

    @property
    def is_word(self) -> bool:
        return self.part_of_speech in WORDS

    @property
    def is_free(self) -> bool:
        return self.subtype in FREE_SUBTYPES

    @property
    def is_number(self) -> bool:
        return self.subtype == NUMBER

    @property
    def is_name(self) -> bool:
        return self.subtype == PROPER_NOUN

    @property
    def is_common_noun(self) -> bool:
        return self.subtype == COMMON_NOUN

    @property
    def is_classical(self) -> bool:
        return self.conjugation.startswith(CLASSICAL)

    @property
    def is_potential(self) -> bool:
        """A godan verb's potential form, which UniDic files under the plain verb (読める, 読む)."""
        return (
            self.part_of_speech == VERB
            and self.conjugation.startswith(LOWER_ICHIDAN)
            and self.written_reading != self.reading
        )
