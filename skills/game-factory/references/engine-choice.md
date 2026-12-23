# Choose an engine

What matters is the path from a change to a game you can check. Use this to pick an engine for a new game or a port. For work inside the chosen engine use [Engine programming](engine.md). This is a research draft: the links were read on 2026-12-21, and we have not compared the engines ourselves.

## Decision by game type

The first choice is Godot 4 with GDScript (its own script language) for 3D, and Phaser for small 2D web games.

| Engine | Cost model | Good choice for | Effort with agents |
|---|---|---|---|
| [Godot 4](https://github.com/godotengine/godot) + GDScript | MIT license | Standard for small teams, 2D and 3D | Scripts and text scenes show in the diff, the command line imports and tests. Check resource references after the editor import. |
| [Phaser](https://github.com/phaserjs/phaser) + TypeScript | MIT license | Fast 2D browser games | Check small changes directly in the browser. A canvas (the drawing area of a web page) needs explicit state output for precise tests. |
| [Bevy](https://github.com/bevyengine/bevy) + Rust | MIT or Apache-2.0 license | Code-centered simulations | Type checking and system tests help with refactoring. Factor in compile times and your own editor tools. |
| [Unity Personal](https://unity.com/products/unity-personal) + C# | Proprietary, free when the conditions are met | Existing Unity content, C# teams | Test [Unity MCP](https://github.com/CoplayDev/unity-mcp) (a server that lets an agent act in the editor). Check prefabs (reusable objects) and references with editor tools. |
| [Unreal Engine](https://www.unrealengine.com/en-US/license) | Proprietary, possible revenue share | Demanding 3D production with suitable hardware | Keep rules in C++ and data. Check Blueprint (visual script) and material changes in the editor with images. |

The order follows from cost, readable changes and testability. There is no controlled comparison of how well agents work with each engine. A [Unity thread from May 2026](https://www.reddit.com/r/Unity3D/comments/1tdex9f/has_anyone_actually_been_using_unity_ai_curious/) describes such a server together with project instructions. That argues for a pilot test on an existing Unity project. Before publication, check the current license terms again.

## Godot as starting point

Record the engine version. Run these from the project folder with the editor installed, and match the [command line reference](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) with your version.

```sh
godot --version
godot --headless --path . --import
godot --headless --path . --quit-after 120
```

`--headless` means without a window. The last command only checks that the game starts and runs a few frames; read the error output too. For real assertions choose a test framework that matches the engine version, such as [gdUnit4](https://github.com/godot-gdunit-labs/gdUnit4). For light, input, sound and performance also start a graphical build for the target.

## Same experiment for two favorites

Build a door with a key, a sound and a saved state ([example](feature-rules.md#example-f01-a-locked-door)). Then move the key and, in a fresh session, add a second door. Use the same requirements, hardware, time limit and reference images. For each agent and engine record the time to the first playable build, manual steps in the editor, broken references and lost requirements. Compare only candidates with a working target build and passed checks. In a tie, choose the simpler installation.
