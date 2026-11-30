# Story Mapping Plugin Resources

Jeff Patton's Story Mapping plugin for Claude, and the resources it uses.

**Landing page:** https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/
**Download:** https://github.com/mrjeffpatton/Story-Mapping-Plugin-Resources/releases/latest/download/story-mapping.zip

## Installing

- **Claude app:** download `story-mapping.zip` and upload it as a plugin.
- **Claude Code:**

      /plugin marketplace add mrjeffpatton/Story-Mapping-Plugin-Resources
      /plugin install story-mapping@story-mapping

## What's here

- `index.html`, `high-five.jpg`: the landing page (GitHub Pages).
- `plugin/`: the current plugin source. Claude Code installs from here.
- `.claude-plugin/marketplace.json`: makes this repo a Claude Code plugin marketplace.
- `usage/`: the opt-in usage note page.
- `inline-images/`: pictures the plugin shows inline (below).

## Releasing a new version

1. Replace `plugin/` with the new version, and bump `version` in `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
2. Update the version on the landing page (`index.html`).
3. Zip the contents of `plugin/` as `story-mapping.zip`, and publish a GitHub release tagged `vX.Y.Z` with that zip attached.

The download link always points at the latest release's `story-mapping.zip`, so the page never needs a new link.

## inline-images/

Small copies of the plugin's pictures, sized for inline visuals in Claude conversations:
WebP, under 400px wide and no more than 400px tall (never enlarged), roughly 3–15 KB each.

The plugin loads them by web address through jsDelivr, for example:

    https://cdn.jsdelivr.net/gh/mrjeffpatton/Story-Mapping-Plugin-Resources@main/inline-images/team-at-the-wall-sketch.webp

They're generated from the plugin's `shared/images/` folder by `shared/scripts/make_inline_images.py`.
