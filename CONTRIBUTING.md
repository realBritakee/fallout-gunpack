# Contributing

Thanks for wanting to help. This is an unofficial port of the Fallout Gunpack for TaCZ, a hobby project without a guarantee of support.

## Before you start

- **Bugs and ideas:** open an issue with the form. Check the [docs](https://realbritakee.github.io/brita-docs/fallout-gunpack) and the existing issues first.
- **Bigger changes:** open an issue before you write code, so we can agree on the idea.
- **Not planned:** new guns and new models. The pack keeps the 8 guns of the original Fallout Gunpack.
- **Credits and licence:** the guns, models and sounds belong to their original authors (see `LICENSE.md` and the credits in the README). Do not add game files, models or sounds from other projects without a fitting licence.

## How the project is built

- The gun pack is written once, in `src/main/resources`.
- `multiversion/build.py` turns it into the formats of every supported Minecraft version and builds one jar per target (Forge, NeoForge, Fabric; 1.18.2 to 26.3). Per-version Java code (the creative tab) lives in `multiversion/loaders`, with compile-only stand-ins for Minecraft classes in `multiversion/stubs`.
- You need Python 3 and a JDK 21 (`JAVA_HOME` set, or installed in the usual place).

## Run the tests

```
python -m unittest discover multiversion
python multiversion/build.py
```

Both must pass. The build checks every jar (metadata, recipes, files, language texts). The jars appear in `build/multiversion`.

## Pull requests

1. Fork the repository and make a branch.
2. Keep the change small and focused: one topic per pull request.
3. Add or update a test for new behaviour or a fixed bug.
4. Update the README and `CHANGELOG.md` if players will notice the change.
5. Test in the game if you can, and say in the pull request which version and loader you tried.
6. Write a short, clear commit message.

## Code style

Match the code around you: small functions, early returns, no silent error handling, comments only where the code is not obvious. Player-visible texts go into the language files (English and German).
