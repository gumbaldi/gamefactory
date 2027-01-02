# Outside sources and updates

[Overview](../README.md)

To install or update a tool for your game, use [the setup commands](outside-tools.md#commands). The steps below are for maintainers who select and record which versions Gamefactory distributes.

Gamefactory leads the work and keeps its own methods. Where others maintain specialist knowledge better, we use theirs. [sources.json](../sources.json), the register, names each outside project: its address, its license, what we use and where. A project that we install or read for ideas also has the exact version (a Git commit). One that we only link to (status `linked`, see [below](#status-values-in-the-register)) has none, and some of these say `see repository` or `see site` instead of a license name. Look the license up there before you use more than the link. Articles are cited where they are used.

Outside guides are linked or installed, not copied into this repository. Agents fetch the small [outside guides](../skills/game-factory/references/tools.md#outside-guides) themselves when a task needs them. They land in your [storage place](outside-tools.md#commands), or in your user data folder if you have not chosen one. By hand:

```bash
python3 tools/setup.py get awesome-gamedev-agent-skills
```

Leave them unlinked in the skill folders, otherwise they compete with our skills.

## Look for news

Look about once a month. The command needs Git and a network and changes nothing.

```bash
python3 tools/check_sources.py
```

Exit code 0 means that every source was checked. News are not an error. 1 means that a stored copy differs from the recorded version. 2 means that a source was not checked: then nothing is known about news there, and the output says `NOT CHECKED`.

## Take over a change

1. **Judge.** Open the listed changes at the source. Outside skills are instructions from strangers. Read the full text and every script before using it, and check that the license still fits.
2. **Take over.** For a tool that the setup installs, the new `commit` in the register is all it takes. Users then run `python3 tools/setup.py update NAME --yes`, see [large outside tools](outside-tools.md#how-it-behaves). Never edit installed files. Our additions belong in our own guides. Rewrite single ideas briefly in our own words and name the source there.
3. **Record.** Set `commit` and `reviewed` (the date of your look) in the register, also when you took nothing over. Update `status`, `use` and `used_in`. Then run the command and the tests again:

   ```bash
   python3 tools/check_sources.py
   python3 -m unittest discover -s tests
   ```

## Status values in the register

| `status` | Meaning |
|---|---|
| `adapted` | Ideas are part of our own guides or scripts. |
| `setup` | A tool that the setup installs, small text guides when needed, the rest on request. |
| `planned` | A source that was read but is not used yet. |
| `noted` | A guide that is read at its source; news are checked. |
| `linked` | A tool or reference that our pages only link to. Recorded with its license, not checked for news. |
