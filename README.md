# peptide injections

the injections [Peptide](https://github.com/otsono/Peptide) lists in its Injections menu. an
injection is a small script that runs inside Fraymakers or SSF2 when Peptide launches the game:
it listens at the hooks Peptide puts in (`tick`, `hit`, `state`, ...) and can add commands and
panels to Peptide itself.

## what is here

| path | what |
|---|---|
| `injections/<id>/` | one injection: `injection.jsonc` and the scripts it names |
| `index.json` | the list Peptide reads, written by `tools/build_index.py` on every merge |
| `tools/build_index.py` | checks every injection and writes the index |

## adding one

1. make a folder `injections/<id>/` with an `injection.jsonc` (copy `hit-counter`'s) and your
   scripts. the id is letters, digits, `-` and `_`.
2. run `python3 tools/build_index.py`. it says what is wrong, if anything.
3. open a pull request. it is read by a person before it is merged: an injection is code that
   runs in somebody's game.

an injection that changes what a match computes (moves a fighter, changes damage) must say
`"changes_match": true`. online, both players need it or the match falls out of step.

## how Peptide trusts it

the index gives a checksum for every file. Peptide downloads a file, compares the checksum, and
installs nothing that does not match what was merged here.
