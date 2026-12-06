# McpSynth community presets

Presets for [McpSynth](https://github.com/MomoPewpew/McpSynth), shared by its users. Every preset is a small JSON
patch: the plugin renders it itself, so auditioning one is instant.

## Browse

- **In the plugin:** the *Community* tab (turn on "Allow network" there). Click a preset to hear it, save the ones
  you like into your library.
- **With your agent:** ask it for sounds ("spacey pads from the community library"); it searches this repo and puts
  candidates in your test bin.

## Share yours

Ask your agent to share a preset ("share the acid arp with the community"): it opens a pull request here for you.
Or open one yourself: add `presets/<category>/<name>.json` with a name, a one-sentence description and tags.
Categories: `pads`, `bass`, `leads`, `keys`, `plucks`, `arps`, `bells`, `fx`, `drums`, `other`.

CI validates and renders every preset (it must make sound, not clip, and stay playable: at most 32 oscillator
voices per note) and a maintainer listens before merging. `index.json` is rebuilt automatically.

## License

All presets are released under [CC0](LICENSE) (public domain): use them in anything, no credit required.
