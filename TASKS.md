# TASKS

Status: IN PROGRESS
Task: Fallout Gunpack for every TaCZ version
Plan step: Step 2 in PLAN.md (waiting for Chris's "continue")
Updated: 2026-12-01

## Current step: Shared content and the format converter
Done when: one command produces the content for all four formats (A, B, C, D) and the check passes.

- [ ] Build: (expand from PLAN.md on "continue")

## Ruled out (with why)
- TaCZ `registerExportResource` from our mod -> Reforged 26.3 never exported our pack (only on first load, and it reads via our class from TaCZ's module); the mod now copies its pack into `<game>/tacz/fallout_gunpack` itself (`PackExporter`, file list in `fallout_gunpack.index`).
- Tag `c:slimeballs` in 26.3 recipes -> does not exist there and broke world loading; format D maps it to `minecraft:slime_ball` (as Reforged does), and the check rejects unknown tags.

## Next
- [ ] Step 3: All loaders for 1.21.1 and 26.3

## Later
- Add a 1.20.1 NeoForge target (TaCZ Reforged `tacz-neoforge-1.20.1-1.1.8-hotfix2.jar` exists); needs Chris's OK to add to PLAN.md, planned for Step 4.
- Issue #2: attachments do not fit the guns.
- Test instances ready in CurseForge: 1.18.2/1.19.2/1.20.1/1.21.1/26.3 Forge, 1.20.1/1.21.1/26.3 Fabric, 1.20.1/26.3 NeoForge, each with its TaCZ jar. 1.18.2 and 1.19.2 Fabric have no TaCZ and are not needed.

## Done
- [x] Step 1: Prove the riskiest target (26.3 NeoForge, Reforged) (proof: `python multiversion/build.py` builds `tacz_fallout-0.2.0+mc26.3-neoforge.jar` and its check passes, exit 0; in-game Chris saw the Fallout guns, tested them and "everything works", confirmed by Chris 2026-12-01)
- [x] Side task: 0.1.2 for 1.21.1 NeoForge (ammo group, damage, pack info, flat ammo icons), confirmed in-game by Chris, committed as 1936915 (not pushed)
