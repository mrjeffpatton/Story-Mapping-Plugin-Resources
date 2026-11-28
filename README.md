# Story Mapping Plugin Resources

Shared resources for the Story Mapping Claude plugin.

## inline-images/

Small copies of the plugin's pictures, sized for inline visuals in Claude conversations:
WebP, under 400px wide and no more than 400px tall (never enlarged), roughly 3–15 KB each.

The plugin loads them by web address through jsDelivr, for example:

    https://cdn.jsdelivr.net/gh/mrjeffpatton/Story-Mapping-Plugin-Resources@main/inline-images/team-at-the-wall-sketch.webp

They're generated from the plugin's `shared/images/` folder by `shared/scripts/make_inline_images.py`.
