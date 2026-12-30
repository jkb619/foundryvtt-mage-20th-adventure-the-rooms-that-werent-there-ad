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

## Supported systems

- **mta20**: [Mage: The Ascension 20th (M20)](https://github.com/jkb619/foundryvtt-mage-20th-system)
- **worldofdarkness**: World of Darkness 20th edition

Each system has its own Adventure pack, character pack and item pack. Foundry shows only the packs that match your world's system.

Requires Foundry VTT v13 or later (verified on v14). The mta20 version needs mta20 1.8.142 or later.

## What's new in 1.2.0 (mta20 version)

- Scenes carry the system's era, Gauntlet and ambience settings, plus a Storyteller note the co-GM reads; the 1968 rooms keep their date.
- 23 sound cues, ready for the Storyteller (or the AI) to make.
- The agents' Devices, the pacification spray and the sedative injector use the current system rules, and every NPC and pregen is ready for the AI combat director.
- A Co-GM Story Bible, so the AI Game Master can run the adventure; a macro that reveals the dream cards to the table.
- Text restored where the original conversion scrambled it, a light prose pass, house rulings labelled, page citations corrected, and a one-page minimum-rules summary.

The World of Darkness version is unchanged.

## Source

`src/` holds the packs as editable JSON. Rebuild a pack with `npx @foundryvtt/foundryvtt-cli package pack -n <pack> --in src/<pack> --out packs`. `dev/build-scripts/` holds the original conversion scripts.

## Installation

In Foundry's **Setup → Add-on Modules → Install Module**, paste this manifest URL:

```
https://raw.githubusercontent.com/jkb619/foundryvtt-mage-20th-adventure-the-rooms-that-werent-there-ad/main/module.json
```

Then enable the module in your world. Open the **The Rooms That Weren't There: Adventure** compendium and click **Import Adventure**.

## Notice

This is a fan-made adventure for personal home play. It is not for sale. Mage: The Ascension and World of Darkness are trademarks of Paradox Interactive AB. This module is not affiliated with or endorsed by Paradox Interactive or Onyx Path Publishing.
