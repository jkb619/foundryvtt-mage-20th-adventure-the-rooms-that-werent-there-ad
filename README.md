# The Rooms That Weren't There

An introductory adventure for **Mage: The Ascension 20th Anniversary Edition**, packaged as a Foundry VTT module.

Four newly Awakened mages follow tarot dreams to the Starlite Motor Court at Mile 31 of old State Route 9. There, nine doors open onto rooms that shouldn't exist, and a Technocratic amalgam arrives disguised as a county condemnation crew.

## What's inside

- The full adventure as journals, plus player handouts
- NPCs and pregenerated mages
- Items, keys and procedures
- Battle maps with walls and lighting, and pocket-world scenes
- Roll tables and tracker macros
- A one-click **Adventure** import

## Supported system

- **mta20**: [Mage: The Ascension 20th (M20)](https://github.com/jkb619/foundryvtt-mage-20th-system), version 1.8.143 or later

Requires Foundry VTT v13 or later (verified on v14).

## What's new in 2.0.3

- The four pregenerated characters have an Essence (the Hermit Questing, Luna Primordial, the Chariot Dynamic, the Tower Pattern) and a short biography that links their dream card. Rank stays blank: none of them has joined a Tradition or Craft yet.
- Each pregenerated character has three signature rotes that fit their concept and tools, all castable with their own Spheres (the Hermit's Lights on the Shoulder, Dead Reckoning and Still Rolling; Luna's Reading the Crowd, A Chill Down the Spine and The Lantern Leans; the Chariot's The Shortest Road, Listen to the Engine and Objects in Mirror; the Tower's Plumb and True, Soft Spot and What Still Grows).
- Re-import the adventure, or the characters from the compendium, to get these changes.
- With mta20 1.8.151 or later, giving a player one of these characters fills in Player with their name and Chronicle with the adventure's name.

## What's new in 2.0.2

- The four pregenerated characters (Hermit, Luna, Chariot and Tower) are marked as pregens, so the system offers them as the adventure's player characters (first steps' Use pregens, and the AI Game Master's "Play them, or make your own?"). Needs mta20 1.8.147 or later for those features.

## What's new in 2.0.1

- Links in the journals work straight from the compendium, before you import the adventure (the Minimum Rules link, the cast's links to their characters). Links within a journal work in both places.

## What's new in 2.0.0

- **The World of Darkness version is gone.** The module now supports only the mta20 system. The worldofdarkness Adventure, character and item packs were removed (they remain in the git history and in the 1.2.0 release). If you run the adventure on the worldofdarkness system, stay on 1.2.0.
- The shared Journals, Scenes, Roll Tables and Macros packs now match the mta20 Adventure exactly: the 1.2.0 text and settings, the new art, the Co-GM Story Bible, the M20 System Notes and the card-reveal macro.
- New art: painted battle maps for the Starlite (night and sleeper view) and the Teague house, a painted background for each of the nine rooms, and nine new postcards. The old art is in `assets/legacy/`.
- All 23 sound cues are made and ready to play from the Cues board: every scene's ambience, the Register's slamming doors, the arriving vans, and music for the 1968 jukebox, the fight in the dark court and the Mending. To use your own, drop a file onto a cue there.
- Walls, doors, lights and map notes on the three battle maps now line up with the pictures. They were offset by the scene padding in earlier versions.

## What's new in 1.2.0

- Scenes carry the system's era, Gauntlet and ambience settings, plus a Storyteller note the co-GM reads; the 1968 rooms keep their date.
- 23 sound cues, ready for the Storyteller (or the AI) to make.
- The agents' Devices, the pacification spray and the sedative injector use the current system rules, and every NPC and pregen is ready for the AI combat director.
- A Co-GM Story Bible, so the AI Game Master can run the adventure; a macro that reveals the dream cards to the table.
- Text restored where the original conversion scrambled it, a light prose pass, house rulings labelled, page citations corrected, and a one-page minimum-rules summary.

## Source

`src/` holds the packs as editable JSON. Rebuild a pack with `npx @foundryvtt/foundryvtt-cli package pack -n <pack> --in src/<pack> --out packs`. `dev/build-scripts/` holds the original conversion scripts, kept as history: they built the old World of Darkness version and are not used for the mta20 packs.

## Installation

In Foundry's **Setup → Add-on Modules → Install Module**, paste this manifest URL:

```
https://raw.githubusercontent.com/jkb619/foundryvtt-mage-20th-adventure-the-rooms-that-werent-there-ad/main/module.json
```

Then enable the module in your world. Open the **The Rooms That Weren't There: Adventure** compendium and click **Import Adventure**.

## Notice

This is a fan-made adventure for personal home play. It is not for sale. Mage: The Ascension and World of Darkness are trademarks of Paradox Interactive AB. This module is not affiliated with or endorsed by Paradox Interactive or Onyx Path Publishing.
