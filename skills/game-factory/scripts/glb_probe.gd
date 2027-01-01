extends SceneTree
# Standalone Godot 4 diagnostic for trusted local binary glTF assets.
var meshes := 0
var triangles := 0
var surfaces := 0
var bounds := AABB()
var names := {}
var missing_uv := 0

func inspect(node: Node, parent_transform: Transform3D) -> void:
    var world := parent_transform
    if node is Node3D:
        world = node.transform if node.top_level else parent_transform * node.transform
    names[str(node.name)] = true
    var mesh: Mesh
    if node is MeshInstance3D:
        mesh = node.mesh
    elif node is ImporterMeshInstance3D and node.mesh != null:
        mesh = node.mesh.get_mesh()
    if mesh != null:
        var box := world * mesh.get_aabb()
        bounds = box if meshes == 0 else bounds.merge(box)
        meshes += 1
        for index in mesh.get_surface_count():
            surfaces += 1
            var arrays := mesh.surface_get_arrays(index)
            if arrays[Mesh.ARRAY_TEX_UV] == null:
                missing_uv += 1
            if mesh is ArrayMesh and mesh.surface_get_primitive_type(index) == Mesh.PRIMITIVE_TRIANGLES:
                var indices = arrays[Mesh.ARRAY_INDEX]
                var count: int = arrays[Mesh.ARRAY_VERTEX].size() if indices == null else indices.size()
                triangles += floori(count / 3.0)
    for child in node.get_children():
        inspect(child, world)

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if args.is_empty() or not args[0].is_absolute_path() or args[0].get_extension().to_lower() != "glb":
        printerr("Expected absolute GLB path followed by optional required node names.")
        quit(2)
        return
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    # Keep embedded textures in memory. Extraction needs the editor's import pipeline.
    state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
    var err := doc.append_from_file(args[0], state)
    if err != OK:
        printerr(error_string(err))
        quit(1)
        return
    var model := doc.generate_scene(state)
    if model == null:
        printerr("Scene generation failed")
        quit(1)
        return
    inspect(model, Transform3D.IDENTITY)
    model.free()
    var missing: Array[String] = []
    for i in range(1, args.size()):
        if not names.has(args[i]):
            missing.append(args[i])
    print(JSON.stringify({"mesh_instances": meshes, "surfaces": surfaces,
        "triangles": triangles, "surfaces_without_uv0": missing_uv,
        "size_xyz": [bounds.size.x, bounds.size.y, bounds.size.z],
        "animations": state.get_animations().size(), "missing_nodes": missing}))
    quit(0 if meshes > 0 and missing.is_empty() else 1)
