"""One-off: split the exported report into page files and apply copy edits.

Run once from the repo root: python3 tools/split_report.py
After this, edit content/*.md directly.
"""
import re
from pathlib import Path

SRC = Path("src/report_export.md")
OUT = Path("content")

md = SRC.read_text()
md = md.replace("\\~", "~")

# Copy edits: direct language, no metaphors or analogies.
EDITS = [
    # Origins
    ("### The unconference metaphor", "### The unconference format"),
    ("The booklet opens on an empty unconference grid: rooms and times round the edge, nothing in the slots. Once people get past the shock of the blank board, they fill it themselves. The funding landscape looked the same: bare at first glance, with a few spaces already taken and many waiting for people to write in.",
     "The booklet opens with an empty unconference schedule: rooms and times around the edge and no sessions listed. At an unconference the participants fill the schedule themselves. The booklet applied the same approach to arts funding: a few independent schemes already existed, and the rest was open for people to organise."),
    ("### The idea worth carrying forward", "### The proposal to carry forward"),
    ("The distinctive move was **devolved, pooled commissioning**. When everyone funds only what they already like, the money stays inside a taste bubble and outsider artists cannot break in. Pooling money and handing the choice to someone else (a board, a mediator, an audience in a room, or chance) is what lets a crowd fund work that challenges the crowd. That principle runs through every avenue proposed in this report.",
     "The central proposal was **pooled funding with devolved decisions**. When people fund only what they already like, money goes to familiar work, and artists outside existing networks find it hard to get funded. If people pool their money and hand the choice to someone else (a board, a mediator, an audience in a room, or a random draw), the fund can pay for work its contributors would not have picked themselves. Every avenue in this report applies that principle."),
    # Landscape
    ("The ACE review opens a window:", "The ACE review creates an opportunity:"),
    ("| 25 regional nominators | Wide regional net |", "| 25 regional nominators | Nominators cover every UK region |"),
    ("The barriers stack, and each one filters for people who already have resources:",
     "The barriers add up, and each one favours people who already have resources:"),
    ("- **Scarcity and fixed windows.** Annual windows mean one miss costs a year;",
     "- **Scarcity and fixed deadlines.** With annual deadlines, missing one means waiting a year;"),
    # Models
    ("Think of it as three ways a group of friends chooses a restaurant: everyone votes (you get the safe favourite), one adventurous friend picks (you might get something remarkable), or you draw from a hat of places that pass a basic bar (nobody's taste filters the options).\n\n", ""),
    ("The format the booklet celebrated still works, but it breaks on volunteer burnout rather than lack of money.",
     "The format the booklet described still works. When it stops, the usual reason is that unpaid organisers burn out, not that money runs short."),
    ("The fix is cheap: a small paid coordinator fee", "Two low-cost changes address this: a small paid coordinator fee"),
    ("IdeasTap (100,000 members, £1.5m+ in grants) closed in 2015 when its single funder stopped: one patron plus free membership is a cliff edge.",
     "IdeasTap (100,000 members, £1.5m+ in grants) closed in 2015 when its single funder stopped. A scheme that depends on one funder ends when that funder withdraws."),
    ("Most bubble-era cultural DAOs failed or shrank; the mechanisms are worth keeping, the tokens are not.",
     "Most cultural DAOs set up during the 2021–22 crypto boom have failed or shrunk. Some of their decision methods are worth keeping; the tokens and blockchains are not needed."),
    ("breadth of support beats depth of pockets.", "many small donations count for more than a few large ones."),
    ("- **Streamed or vested payments** that behave like a stipend.", "- **Regular scheduled payments** that work as a stipend."),
    ("- **Small pots spent regularly**, which are harder to raid than a large treasury.",
     "- **Small funds spent regularly**, which are less exposed to takeover than a large treasury."),
    # Inclusion
    ("Inclusion has to be designed at four separate gates, because an artist can be lost at any of them:",
     "Inclusion has to be designed at four separate stages, because an artist can drop out at any of them:"),
    ("### Levers, by gate", "### Measures at each stage"),
    ("| Gate | Lever | Precedent |", "| Stage | Measure | Precedent |"),
    ("| Irish BIA and CRNY lessons on benefit cliff edges |", "| Irish BIA and CRNY experience of recipients losing benefits |"),
    ("This is New Patrons' core trick, and it answers the booklet's bubble problem.",
     "This is the core method of New Patrons, and it addresses the booklet's concern that people fund only what they already like."),
    ("Panellists, shortlisted artists and coordinators: unpaid participation filters for people who can afford it.",
     "Panellists, shortlisted artists and coordinators: unpaid roles exclude people who cannot afford to give their time free."),
    ("Transparency is the cheapest trust there is.", "Publishing this costs little and builds trust."),
    # Avenues
    ("Five avenues are worth exploring, and they work best as interchangeable parts of one kit rather than rival schemes.",
     "Five avenues are worth exploring. They work best as parts of one kit rather than as separate schemes."),
    ("This is the 2013 subscription idea, updated with what the music commissioning circles and the DAO failures teach. Think of it as a book club that commissions instead of reads: members agree to pay in, and accept that the choice is not theirs individually.",
     "This is the 2013 subscription idea, updated with lessons from music commissioning circles and from the failed DAOs. Members agree to pay in and accept that they do not choose individual works."),
    ("the board becomes a new taste bubble (mitigate by rotation)", "the board settles into narrow preferences (mitigate by rotating it every year)"),
    ("The Draw takes taste out of selection entirely, which is the most reliable way to stop the money following existing networks. It is the raffle principle applied to grants: everyone who clears a basic bar has an equal chance.",
     "The Draw removes judgement about the work from selection. This is the most reliable way to stop money following existing networks. Everyone who meets the eligibility criteria has an equal chance."),
    ("a pocket-sized version of Ireland's basic income that buys time rather than a project.",
     "a small-scale version of Ireland's basic income that pays for time rather than a project."),
    ("Create Oxford and Who Wants to Be… proved the format; SOUP proved where it breaks. The redesign keeps the theatre and fixes the room-vote problem by controlling what reaches the ballot.",
     "Create Oxford and Who Wants to Be…? showed the format works; Detroit SOUP showed how it fails. The redesign keeps the live event and deals with the weakness of a room vote by controlling which proposals reach the ballot."),
    ("Create Oxford and Who Wants to Be…? proved the format; SOUP proved where it breaks. The redesign keeps the theatre and fixes the room-vote problem by controlling what reaches the ballot.",
     "Create Oxford and Who Wants to Be…? showed the format works; Detroit SOUP showed how it fails. The redesign keeps the live event and deals with the weakness of a room vote by controlling which proposals reach the ballot."),
    ("- **Strategic value.** The most visible part of the kit: it recruits Pot members and makes the funding process itself a public cultural event, as The People Speak intended.",
     "- **Why it matters.** It is the most public part of the kit. It recruits Pot members and makes the funding decision itself a public cultural event, as The People Speak intended."),
    ("This is the most ambitious avenue and the one with no UK equivalent. It suits the provocation \"who decides what counts as art?\" because it hands the *why* to people who have never commissioned anything, and the *who* to a mediator.",
     "This is the most ambitious avenue and the only one with no UK equivalent. It responds to the provocation \"who decides what counts as art?\": people who have never commissioned anything decide *why* a work should exist, and a mediator helps decide *who* makes it."),
    ("Pass It On finds the people funders never reach by asking artists to fund each other. It works like a chain of recommendations from friends rather than a public advert: each link reaches a little further outside the funder's circle.",
     "Pass It On reaches artists that funders do not find, by asking funded artists to choose who is funded next. Each round moves further from the original organisers' contacts."),
    ("- **Risks.** Friendship networks still shape choices; chains can stall.",
     "- **Risks.** Personal networks still shape choices; a sequence can stop if someone does not nominate."),
    ("and a fallback to the Draw when a link breaks deal with both.", "and a fallback to the Draw when a nomination is not made deal with both."),
    # Relaunch
    ("The kit is the product; the chapters are the proof.", "The kit is what the project produces; the chapters test whether it works."),
    ("Keeping **The Arts UnCouncil** as the umbrella preserves the 2013 lineage and the provocation (it is the un-official, un-bureaucratic counterpart to the councils).",
     "Keeping **The Arts UnCouncil** as the overall name keeps the connection to the 2013 project and its challenge to the official arts councils."),
    ("(umbrella; chapters named by place, e.g. \"UnCouncil Peckham\")", "(overall name; chapters named by place, e.g. \"UnCouncil Peckham\")"),
    ("- **Pot Luck**: a pooled pot plus chance; works well for a Draw-led or soup-night chapter.",
     "- **Pot Luck**: a pooled fund plus a random draw; suits a chapter that leads with the Draw or a pitch night."),
    ("Published as a website and a printable booklet, in the spirit of the original Bookleteer edition.",
     "Published as a website and a printable booklet, like the original Bookleteer edition."),
    ("### Campaign hooks", "### Links to current policy"),
    ("Time grants from the Draw generate small-scale UK evidence alongside it.", "Time grants from the Draw would produce small-scale evidence from England to set alongside it."),
    ("| Shows the fund as a first rung |", "| Shows whether the fund helps people reach other funding |"),
    ("| Tests the booklet's core aim of escaping the taste bubble |", "| Tests the booklet's core aim: funding work members would not have chosen |"),
    ("| Tests whether pooled, delegated funding holds people |", "| Tests whether members stay with pooled, delegated funding |"),
    ("giving the evidence base a life beyond PDFs.", "so the evidence is available as data as well as in reports."),
]

missing = []
for old, new in EDITS:
    if old in md:
        md = md.replace(old, new)
    else:
        missing.append(old[:80])

# Split on level-2 headings.
parts = re.split(r"(?m)^## ", md)
head, sections = parts[0], parts[1:]
PAGES = {
    "Summary": "summary",
    "Origins": "origins",
    "The current landscape": "landscape",
    "Alternative models": "models",
    "Design principles for inclusion": "inclusion",
    "Proposed avenues": "avenues",
    "Relaunch": "relaunch",
    "Appendix and sources": "sources",
}
OUT.mkdir(exist_ok=True)
for sec in sections:
    title, body = sec.split("\n", 1)
    slug = next(v for k, v in PAGES.items() if title.startswith(k))
    (OUT / f"report-{slug}.md").write_text(f"# {title.strip()}\n{body.rstrip()}\n")
    print(slug, len(body))

print("MISSING EDITS:", *missing, sep="\n  ")
