# Whisker Quest for YAM

Each agent panel has a pixel cat. When the agent works, its cat fights. Switch spaces to change the landscape. Release 7 includes the complete Herdr attack poses and effect glyphs. Updated YAM hosts play the original 90 ms battle timeline with hit-based HP, individual special gauges, two waves and a boss. Older hosts use the compatibility animation. Release 6 separates the animated victory banner from the treasure chest. Release 5 adds the seven original Herdr space pictures, Galmuri9 labels and animated agent portraits. The battle stays below the tabs and scales across the panel area. Older hosts retain the static portraits.

![A campfire on Frost Ridge](camp.png)

## Install

Choose **Settings → Appearance → Custom → Whisker Quest** in [YAM](https://rdeepak2002.github.io/yam/). The bundled version works offline. Click **Update** to check GitHub. **Auto-update on launch** is off until you enable it. Choose IntelliJ or VS Code to pause your custom theme. Select Custom to bring it back.

Release 4 gives each space a still landscape with its own colors. The first seven spaces have different scenery. A space keeps its scene when reordered on YAM builds that support `spaceSlot`. Release 8 follows YAM’s appearance with a separate light palette for each landscape. The characters, artwork and battle timing stay the same. Reduce Motion freezes the sprites.

Each agent has a cat. The stage shows up to four from the visible tab, prioritizing active agents. Test combos, forging, banners, potions, grimoire reading, footprints and meteor effects follow activity hints from YAM. Three waves culminate in the Vacuum Golem. The enemy health bar drains as the party hits it. Full gauges trigger signature moves with animated beams and impacts. Watch for counterattacks, the victory banner and treasure. The bars represent the battle. YAM has no access to your account quota. Idle agents camp, requests wake their cats and a completed turn reveals treasure. Cats leave the stage when you switch to a tab without agents. YAM classifies visible work locally. A missing spinner or an unfamiliar CLI can make a busy cat appear idle. No terminal text goes to the script.

The publisher’s Ed25519 public key is `nwOjE2tqAR0YI2xePJAFuPpN3M3Rupn+JSjkxrzfL5k=`. The YAM app pins this key. The theme only has access to the drawing language and a small set of workspace events.

## Build a fork

Read [theme.py](theme.py) to change the palette, party size or behavior. To rebuild on macOS, install the Xcode command line tools and Python 3.9 or newer. Clone [the artwork source](https://github.com/rdeepak2002/herdr-whisker-quest) beside this checkout at revision `216da90f07e32e1be23ff99667d97b60796a3f83`. Use your fork’s owner and repository below.

```sh
xcrun swift Export.swift ../herdr-whisker-quest
python3 pack.py owner/repository 1
```

The exporter converts layered glyph outlines and backgrounds to premultiplied RGBA strips. The packer compresses each strip and signs the manifest, source and artwork. It creates a new private key per repository in `~/Library/Application Support/YAM Theme Publisher`. Keep this folder private and back it up. Publish only the public key and the signed `theme.yam`. Increase the integer release on each update. Test the package through **Add from GitHub…** in YAM. Verify the publisher key there before following a new source.

## Credits

The twelve cats, eight monsters, props and seven locations come from the AI-generated artwork of [Herdr Whisker Quest](https://github.com/rdeepak2002/herdr-whisker-quest/blob/216da90f07e32e1be23ff99667d97b60796a3f83/NOTICE). This adaptation includes rendered pixel frames and new AI-generated theme code. YAM supplies Galmuri9 under the SIL Open Font License. The theme selects the face by name.
