# Examine a running game

Choose the smallest tool that answers the open question. This is a research draft: the links were read on 2026-12-21, and we have not tried these servers ourselves.

## When is a server worthwhile?

MCP (Model Context Protocol) is a standard way to give an agent access to tools and running programs. Such a tool is called an MCP server. A skill describes work steps, and a command line program can repeat them. For exports that must be repeatable, use scripts first. For questions about the current state of an editor or a running game, try a server.

| Question | Candidate | First evidence |
|---|---|---|
| Does it start the right scene? | [Coding-Solo Godot MCP](https://github.com/Coding-Solo/godot-mcp) | Start the project, find a deliberate error message in a test project, stop |
| What does the player see? | [slangwald Godot MCP](https://github.com/slangwald/godot-mcp) (made for Godot 4.6) | Press a button, compare the runtime scene tree and a screenshot before and after |
| Which objects are in the Blender editor? | [Blender MCP](https://github.com/ahujasid/blender-mcp) | Compare selection and dimensions with the editor. Afterwards save the batch export as a Python script for Blender. |
| Does the web export work? | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Operate the menu, then save the same steps as a fixed browser test. For a WebGL (browser 3D) canvas, also output game state and image. |
| Which render pass changes the color? | [RenderDoc MCP](https://github.com/jexerdai/RenderDoc-MCP) | Open a known capture (a recorded frame) and compare the bindings of one draw call with the RenderDoc window. The Python and RenderDoc versions must match. |

[Godot users report](https://www.reddit.com/r/godot/comments/1q463ok/9_tools_9k_tokens_a_minimalist_observationfocused/) both success and setup problems. Those reports are about the project presented there, not about the servers in the table. With each agent you use, check on its own that it finds the tools, can call them and gets results.

## Analyze your own or shared games

1. **Reconstruct behavior.** Example: how a jump feels. At a constant frame rate, mark the frame of the input, takeoff, top and landing. Frames divided by frames per second gives seconds. Compare short and long presses five times each. Derive your own target curve from this. The measurement says nothing about how the game is built inside.
2. **Examine assets.** If the source project of a Unity game is lost, try [AssetRipper](https://github.com/AssetRipper/AssetRipper) on a copy of your own build. Compare one mesh and its material with a known original. Exported data can lose editor information. For a GLB file (a 3D model in one binary glTF file), [check format and textures](art.md#example-a-rusty-fuse-box) first.
3. **Narrow down graphics errors.** Use [RenderDoc](https://github.com/baldurk/renderdoc) to capture a faulty frame of your own application, if it supports it. Trace the wrong pixel to its draw call. Compare input texture, shader, depth test and output with a good frame. If the input is already wrong, search at the import. Measure speed afterwards without a capture ([performance](performance.md)).

## Operate a server safely

Before installation, read its source and dependencies, fix the version and use a separate copy of the project without keys or passwords. Prefer a local connection. Judge write access, running any Python code and outside services one by one. A prompt alone does not limit rights. If something changes that should not, stop and check the diff. Do not take over assets that are not yours and do not get around protection mechanisms.

Keep the server if it gives the same diagnosis faster than a script in two fresh sessions. Count setup, context used, failed attempts and manual corrections.
