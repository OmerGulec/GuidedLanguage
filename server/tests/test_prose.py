from api.prose import Heading, Items, Paragraph, Run, blocks, taught
from api.ruby import Ruby


def unread(text: str) -> list[Ruby]:
    return []


def test_a_lesson_comes_apart_into_headings_paragraphs_and_lists_with_bold_kept() -> None:
    text = "\n".join(
        [
            "The action is under way at the time spoken of.",
            "",
            "## Look-alikes",
            "",
            "**The dictionary form.** 読む alone does not mean",
            '"is reading".',
            "",
            "## Notes",
            "",
            "1. On its own, いる means **to be there**.",
            "2. Some references, as",
            "   [Imabi](https://imabi.org/), place it elsewhere.",
            "",
            "- 読む",
        ]
    )

    assert blocks(text, unread) == [
        Paragraph(
            runs=[Run(text="The action is under way at the time spoken of.", bold=False, ruby=[])]
        ),
        Heading(text="Look-alikes", ruby=[]),
        Paragraph(
            runs=[
                Run(text="The dictionary form.", bold=True, ruby=[]),
                Run(text=' 読む alone does not mean "is reading".', bold=False, ruby=[]),
            ]
        ),
        Heading(text="Notes", ruby=[]),
        Items(
            numbered=True,
            items=[
                [
                    Run(text="On its own, いる means ", bold=False, ruby=[]),
                    Run(text="to be there", bold=True, ruby=[]),
                    Run(text=".", bold=False, ruby=[]),
                ],
                [Run(text="Some references, as Imabi, place it elsewhere.", bold=False, ruby=[])],
            ],
        ),
        Items(numbered=False, items=[[Run(text="読む", bold=False, ruby=[])]]),
    ]


def test_a_session_shows_a_lesson_without_its_notes() -> None:
    text = "Under way.\n\n## Notes\n\n1. A footnote.\n\nMore notes.\n\n## Look-alikes\n\nは."

    assert taught(blocks(text, unread)) == [
        Paragraph(runs=[Run(text="Under way.", bold=False, ruby=[])]),
        Heading(text="Look-alikes", ruby=[]),
        Paragraph(runs=[Run(text="は.", bold=False, ruby=[])]),
    ]


def test_each_heading_and_run_carries_the_ruby_of_its_own_text() -> None:
    def ruby(text: str) -> list[Ruby]:
        return [Ruby(start=0, end=len(text), kana=text)]

    assert blocks("## 読む\n\n**私**の本", ruby) == [
        Heading(text="読む", ruby=ruby("読む")),
        Paragraph(
            runs=[
                Run(text="私", bold=True, ruby=ruby("私")),
                Run(text="の本", bold=False, ruby=ruby("の本")),
            ]
        ),
    ]
