# Greek New Testament morphology reader: Claude Code instructions

morph.gnt-reader.com shows the Greek New Testament with each word divided into its parts, with its grammar and an
English gloss: 27 books, 260 chapters.

## What governs the work

- **This reader is on the same basis as the other five** (Stan, 2026-12-19). The plan is `atu-nlp-wiki/admin/rebuild-plan.md`.
  What still holds from earlier rulings is in `atu-nlp-wiki/admin/rulings-in-force.md`.
- **The pages now online stay as they are** until a replacement is checked and Stan approves it.
- The old line rules, overrides and adjudications govern nothing in new work.
- **Everything that stays has to be justified,** and a change carries its documentation with it.

## Who does what

| Who | Does |
|---|---|
| **This repo** | the website: pages, display, what gets published |
| **CodPipe** (Codex, `atu-pipeline`) | the computing: checking editions, word numbers, parses, Text-Fabric, layers |
| **ClWiki** (`atu-nlp-wiki`) | research, how results are evaluated, the plan |
| **ClAM** (`atu-method`) | advice on method and source; decisions, open and made |
| **CodAM** (Codex) | leads the clean-up, challenges designs |

The programs that analyze the words stay here while the online edition needs them. They move to `atu-pipeline` only after
the same results have been shown there.

## The edition now online

| What | Where |
|---|---|
| the published site | `docs/` |
| Chapter data, cached verse counts and recorded Greek input hashes. A matching hash alone does not establish that the rendered page matches the source. | `build/` |
| book identifiers, chapter counts and navigation | `src/books.py`, `build/verse_counts.json` |
| sources: MorphGNT, greek-inflexion, morphological-lexicon; their credits | `data/`, `NOTICE.md` |
| word analysis and glosses | `src/morpheus.py`, `src/generate_chapter.py`, `src/inflect_gloss.py` |
| turns chapter data into pages | `src/build_html.py`, `templates/reader.html` |
| rebuilds chapters | `src/bulk_generate.py`, `src/sync_senselines.py` |
| checks, and the findings allowed for now | `src/build_gate.py`, `src/validate_chapter.py`, `src/validate_glosses.py`, `data/validator-waivers.json` |

The Greek lines come from `readers-gnt/data/text-files/v1.5/grk/`. Never write to `readers-gnt`. When its text or lines
change, check the edition and the words here before rebuilding anything.

## Rules

- **This repository is public, and every push to `main` publishes `docs/` as it stands.** Look at every commit before a
  push, and compare the live page afterward. Nothing internal goes into `docs/`. Keep `CNAME` and `.nojekyll`.
- Keep every license, credit and source declaration. Keep restricted material out of Git and the published site. Verify
  that private storage is excluded before adding anything to it.
- Keep every Greek word, its order and its verse.
- Never raise an allowance in `data/validator-waivers.json` to make a check pass.
- After a rebuild, make sure that every page was really written and holds the new data. Look at some of them. The checks
  test structure; they do not prove that an analysis is right.
- Treat missing sense-line sources, alignment warnings and failed HTML generation as unresolved build failures, even when
  the program exits successfully. Check the English glosses separately from the morphology gate.
- Remove an old program only after checking what calls it. Never delete untracked or private files in a clean-up.
- The words on the site are for readers: no internal terms such as "gold", "v1.5" or "substrate".
- Before acting on a decision made in another repo, read it there. Open decisions:
  `atu-method/method-pending-decisions.md`; made: `atu-method/method-decision-log.md`.
