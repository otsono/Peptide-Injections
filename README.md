# peptide injections

the injections [Peptide](https://github.com/otsono/Peptide) lists in its Injections menu. an
injection is a small package of script that runs inside Fraymakers or SSF2 when Peptide launches
the game. it listens for what happens in a match the way a Fraymakers script does
(`Peptide.addEventListener(PeptideEvent.HIT_RECEIVED, function(event) { ... })`), can draw text,
boxes and its own pictures over the game, and can add commands, panels and its own code to
Peptide itself.

browse them at **https://otsono.github.io/Peptide-Injections/**, or in Peptide's own Injections menu.

## what is here

| path | what |
|---|---|
| `injections/<id>/` | one injection: `injection.jsonc`, the scripts it names, and any pictures it draws |
| `index.json` | the list Peptide reads, written by `tools/build_index.py` on every merge |
| `tools/build_index.py` | checks every injection and writes the index |
| `index.html` | the page that lists them, read from `index.json` |
| `API.md`, `api.html` | what an injection can use, and the page that shows it. `API.md` is copied from each Peptide release: change it in the Peptide repository |

## writing one

[API.md](API.md) lists everything an injection can use: the manifest, events, the fighters,
drawing and pictures, and code on Peptide's side. the same notes are a page at
https://otsono.github.io/Peptide-Injections/api.html.

## contributing

pull requests are welcome from anyone: a new injection, a fix to one, or a fix to the page.
[CONTRIBUTING.md](CONTRIBUTING.md) has the steps and what a reviewer looks for.

one rule is not negotiable: **nothing in this repository documents how Fraymakers, FrayTools or
SSF2 work inside**, and an injection here does not override or import a game's own classes. if
yours needs something Peptide's events and helpers do not give it,
[open an issue on Peptide](https://github.com/otsono/Peptide/issues) and it can be given a name
of Peptide's own. the full rule is in CONTRIBUTING.md.

an injection that changes what a match computes (moves a fighter, changes damage) must say
`"online_safe": false` and `"changes_match": true`. Peptide switches online matchmaking off while
one is on. one that only does its work when every player has it, and plays like the plain game
otherwise, says `"online_safe": "fallback"`.

## how Peptide trusts it

the index gives a checksum for every file. Peptide downloads a file, compares the checksum, and
installs nothing that does not match what was merged here.
