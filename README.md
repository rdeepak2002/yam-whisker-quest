# Whisker Quest for YAM

A party of pixel cats travels with your workspace. Your agents write, cast spells and call for attention. Choose **Camp** to rest by the fire, **Explore** to meet a monster, or **Travel** to visit the next landscape.

![A campfire on Frost Ridge](camp.png)

## Install

Choose **Settings → Appearance → Whisker Quest** in [YAM](https://github.com/rdeepak2002/yam). The bundled version works offline. YAM checks the signed package on this repository’s main branch when the theme starts. Choose **Off** to return to the base palette.

The first five agents in the active space get cats. Empty spaces have three adventurers of their own. Each space starts in a landscape based on its ID. Reduce Motion freezes the sprites without disabling the controls.

The publisher’s Ed25519 public key is `nwOjE2tqAR0YI2xePJAFuPpN3M3Rupn+JSjkxrzfL5k=`. The YAM app pins this key. The theme only has access to the drawing language and a small set of workspace events.

## Build a fork

Read [theme.py](theme.py) to change the palette, party size or behavior. To rebuild on macOS, install the Xcode command line tools and Python 3.9 or newer. Clone [the artwork source](https://github.com/rdeepak2002/herdr-whisker-quest) beside this checkout at revision `216da90f07e32e1be23ff99667d97b60796a3f83`. Use your fork’s owner and repository below.

```sh
xcrun swift Export.swift ../herdr-whisker-quest
python3 pack.py owner/repository 1
```

The exporter converts layered glyph outlines and backgrounds to premultiplied RGBA strips. The packer compresses each strip and signs the manifest, source and artwork. It creates a new private key per repository in `~/Library/Application Support/YAM Theme Publisher`. Keep this folder private and back it up. Publish only the public key and the signed `theme.yam`. Increase the integer release on each update. Test the package through **Choose Theme…** in YAM. Verify the publisher key there before following a new source.

## Credits

The twelve cats, eight monsters, props and seven locations come from the AI-generated artwork of [Herdr Whisker Quest](https://github.com/rdeepak2002/herdr-whisker-quest/blob/216da90f07e32e1be23ff99667d97b60796a3f83/NOTICE). This adaptation includes rendered pixel frames and new AI-generated theme code. The Herdr scripts and fonts stay in the original project.
