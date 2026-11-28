from api.prose import Heading, Items, Paragraph, Run, blocks, taught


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

    assert blocks(text) == [
        Paragraph(runs=[Run(text="The action is under way at the time spoken of.", bold=False)]),
        Heading(text="Look-alikes"),
        Paragraph(
            runs=[
                Run(text="The dictionary form.", bold=True),
                Run(text=' 読む alone does not mean "is reading".', bold=False),
            ]
        ),
        Heading(text="Notes"),
        Items(
            numbered=True,
            items=[
                [
                    Run(text="On its own, いる means ", bold=False),
                    Run(text="to be there", bold=True),
                    Run(text=".", bold=False),
                ],
                [Run(text="Some references, as Imabi, place it elsewhere.", bold=False)],
            ],
        ),
        Items(numbered=False, items=[[Run(text="読む", bold=False)]]),
    ]


def test_a_session_shows_a_lesson_without_its_notes() -> None:
    text = "Under way.\n\n## Notes\n\n1. A footnote.\n\nMore notes.\n\n## Look-alikes\n\nは."

    assert taught(blocks(text)) == [
        Paragraph(runs=[Run(text="Under way.", bold=False)]),
        Heading(text="Look-alikes"),
        Paragraph(runs=[Run(text="は.", bold=False)]),
    ]
