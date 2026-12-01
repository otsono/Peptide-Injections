# contributing

pull requests are welcome from anyone. you do not need to ask first, and a small injection is
a fine first one. if you are not sure an idea fits, open an issue and say what you want to make.

## adding or changing an injection

1. fork this repository and make a folder `injections/<id>/` (letters, digits, `-` and `_`).
2. give it an `injection.jsonc` and the scripts it names. copy one that is close to what you
   want: `hit-counter` listens for events and adds a command and a panel, `name-tags` draws
   and carries a picture, `obs-scoreboard` has code on Peptide's side.
3. run `python3 tools/build_index.py`. it says what is wrong, if anything, and writes the index.
4. try it: `peptide injection install injections/<id>`, then launch a game with it ticked.
5. open a pull request and say what it does and which game you ran it on.

a person reads every pull request before it is merged, because an injection is code that runs
in somebody's game. expect questions; they are not a no.

## what a good one looks like

- **readable.** named values instead of bare numbers, one statement to a line, braces on every
  `if`, a comment where the reason is not obvious. somebody else will read it before trusting it.
- **honest about the match.** if it changes what a match computes (moves a fighter, changes
  damage), its manifest says `"changes_match": true`. online, both players need it.
- **says which Peptide it needs.** if it uses something that came after Peptide's first
  version with injections, its manifest says `"needs_peptide": "<version>"`, so an older
  Peptide tells its user to update instead of failing in the game.
- **nothing loaded during a match.** pictures are listed under `"images"` and loaded before
  the match starts.
- **its own work.** only what you wrote or have the right to share.

## the rule about the games' internals

this is the one rule that is not about quality. **nothing in this repository documents how
Fraymakers, FrayTools or SSF2 work inside.** Team Fray asked for this of Peptide, Peptide holds
SSF2 to the same line, and this repository follows both.

not accepted, in a script, a comment, a manifest, a readme, a commit message or a pull request:

- how to decompile, unpack or patch a game or its tools
- explanations of a game's internal code: what its classes and functions do, how they call each
  other, how its data is laid out, lists or maps of its internal names
- code, bytecode or disassembly taken from a game, pasted or paraphrased line for line
- a game's own files: sprites, sounds, packages, data files, or text pulled out of them
- keys, checksums or anything else that belongs to a game

what is fine:

- the public Fraymakers scripting API, and Peptide's own names (`Peptide.addEventListener`,
  `PeptideEvent`, `draw`, `getCharacters`). most injections need nothing else.
- saying what your injection does, in your own words.
- a script that overrides or imports one of a game's own classes naming that class and
  function, because it cannot work without the name. it names what it needs and no more, and
  its comments say what *your* code does, never how the game's code works. prefer an event to
  an override wherever an event will do. a reviewer may ask you to.

if you learned something about a game's insides while making an injection, it stays on your
machine. a pull request that includes it will be asked to take it out before it is merged, and
one that cannot work without explaining it will not be merged.

## fixing the page or the tools

`index.html` is the page at https://otsono.github.io/Peptide-Injections/ and `tools/` is the
checker. pull requests for either are as welcome as injections.

`API.md` is the exception: it is Peptide's own file, copied here from each Peptide release, so
a change made here is overwritten. fix it in the Peptide repository
(`injections/API.md`) and it arrives with the next release.
