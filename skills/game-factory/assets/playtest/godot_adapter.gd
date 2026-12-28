extends Node
## Connects a Godot 4.4+ web build to the playtest recorder. Copy this file into the game.
##
## Add one instance to the scene tree root when the address contains ?playtest, for example
##   if Adapter.wanted(): get_tree().root.add_child.call_deferred(Adapter.new())
## Games can fill in what only they know:
##   freeze_allowed  Callable() -> bool        false where the game runs on, such as online or while loading
##   game_state      Callable() -> Dictionary  place, time, weapon, opponents, last lines and sounds
##   describe        Callable(node, hit) -> Dictionary   game names for a hit, merged into the answer
##   overlay_at      Callable(point) -> Dictionary   displays drawn by code, which have no node of their own
##   known_targets   Callable() -> Array       [{x, y, object}] for the check before a session

var freeze_allowed: Callable
var game_state: Callable
var describe: Callable
var overlay_at: Callable
var known_targets: Callable

var _callback: JavaScriptObject
var _was_paused := false
var _triangles := {}


static func wanted() -> bool:
	return OS.has_feature("web") and "playtest" in str(JavaScriptBridge.eval("location.search", true)).trim_prefix("?").split("&", false)


func _ready() -> void:
	name = "Playtest"
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not OS.has_feature("web"):
		return
	_callback = JavaScriptBridge.create_callback(_called)
	JavaScriptBridge.get_interface("window").set("playtestGodot", _callback)
	JavaScriptBridge.eval("""window.playtest = (() => {
		const call = (part, x = 0, y = 0) => { const out = {}; window.playtestGodot(part, x, y, out); return JSON.parse(out.value ?? 'null') };
		return {freeze: () => call('freeze'), resume: () => call('resume'), state: () => call('state'),
			view: camera => call('view', JSON.stringify(camera ?? null)),
			pick: (x, y) => call('pick', x, y), targets: () => call('targets')};
	})()""", true)


func _called(args: Array) -> void:
	var result: Variant
	match str(args[0]):
		"freeze": result = freeze()
		"resume": resume()
		"state": result = state()
		"view": result = view(JSON.parse_string(str(args[1])))
		"pick": result = pick(Vector2(args[1], args[2]))
		"targets": result = known_targets.call() if known_targets.is_valid() else []
	args[3].value = JSON.stringify(result)


func freeze() -> bool:
	if freeze_allowed.is_valid() and not freeze_allowed.call():
		return false
	_was_paused = get_tree().paused
	get_tree().paused = true
	return true


func resume() -> void:
	get_tree().paused = _was_paused


func state() -> Dictionary:
	var result := {}
	if game_state.is_valid():
		result.merge(game_state.call())
	var camera := get_viewport().get_camera_3d()
	if camera:
		result["camera"] = {"position": _numbers(camera.global_position), "rotation": _numbers(camera.global_rotation_degrees), "fov": camera.fov}
	var flat := get_viewport().get_camera_2d()
	if flat:
		result["camera"] = {"position": [flat.global_position.x, flat.global_position.y], "zoom": flat.zoom.x}
	return result


## Looks from a recorded place for a picture before and after a change. Null goes back to the game.
func view(camera: Variant) -> bool:
	var old := get_node_or_null("View")
	if old:
		remove_child(old)
		old.queue_free()
	if not camera is Dictionary or camera.position.size() != 3:
		return old != null
	var eye := Camera3D.new()
	eye.name = "View"
	eye.fov = camera.fov
	var current := get_viewport().get_camera_3d()
	if current:
		eye.cull_mask = current.cull_mask
		eye.near = current.near
		eye.far = current.far
	add_child(eye)
	eye.global_position = Vector3(camera.position[0], camera.position[1], camera.position[2])
	eye.global_rotation_degrees = Vector3(camera.rotation[0], camera.rotation[1], camera.rotation[2])
	eye.make_current()
	return true


## `at` counts from 0 to 1 across the visible game.
func pick(at: Vector2) -> Dictionary:
	var point := at * get_viewport().get_visible_rect().size
	var result := {}
	var interface: Array[Dictionary] = []
	var drawn: Dictionary = overlay_at.call(point) if overlay_at.is_valid() else {}
	if drawn:
		interface.append(drawn.merged({"kind": "interface"}))
	else:
		interface = _pick_interface(point)
	var solid := _pick_3d(point)
	if solid.is_empty():
		solid = _pick_2d(point)
	if not interface.is_empty():
		result = interface[0]
		if not solid.is_empty():
			result["behind"] = solid.get("object")
	elif not solid.is_empty():
		result = solid
	else:
		result = {"object": "background"}
	result.erase("node")
	return result


# ---- interface

func _pick_interface(point: Vector2) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	var whole := get_viewport().get_visible_rect().get_area()
	for control: Control in get_tree().root.find_children("*", "Control", true, false):
		if not control.is_visible_in_tree() or control is Container or control.get_class() == "Control" and not control.get_script():
			continue
		if control.get_viewport() != get_viewport() or _alpha(control) < .05:
			continue
		var place := control.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, control.size)
		# A surface across the whole screen only counts if nothing can be seen through it.
		if not place.has_point(point) or place.get_area() > whole * .6 and not _covers(control):
			continue
		# A crosshair made of "+" would hide what the player aims at.
		var words := str(control.text).strip_edges() if "text" in control else ""
		if control is Label and words.to_lower() == words.to_upper() and not words.is_valid_float():
			continue
		var layer := control.get_canvas_layer_node()
		var hit := {"object": _title(control), "kind": "interface", "path": str(control.get_path()), "node": control,
			"area": place.get_area(), "layer": layer.layer if layer else 0}
		if words:
			hit["text"] = words.left(200)
			if str(control.name).begins_with("@"):
				hit["object"] = "text “%s”" % words.left(40)
		found.append(_named(control, hit))
	found.sort_custom(func(a, b): return a.layer > b.layer if a.layer != b.layer else a.area < b.area)
	for hit in found:
		hit.erase("area")
		hit.erase("layer")
		hit.erase("node")
	return found


func _covers(control: Control) -> bool:
	if _alpha(control) < .95 or control.material:
		return false
	return control is ColorRect or control is TextureRect and control.texture and not control.texture.has_alpha()


func _alpha(item: CanvasItem) -> float:
	var value := item.self_modulate.a
	var node: Node = item
	while node is CanvasItem:
		value *= node.modulate.a
		node = node.get_parent()
	if item is ColorRect:
		value *= item.color.a
	return value


# ---- flat worlds

func _pick_2d(point: Vector2) -> Dictionary:
	var best := {}
	for item: Node2D in get_tree().root.find_children("*", "Node2D", true, false):
		if not item.is_visible_in_tree() or item.get_viewport() != get_viewport() or _alpha(item) < .05:
			continue
		var local := item.get_global_transform_with_canvas().affine_inverse() * point
		var inside := false
		if item is Sprite2D and item.texture:
			inside = item.get_rect().has_point(local) and item.is_pixel_opaque(local)
		elif item is Polygon2D:
			inside = Geometry2D.is_point_in_polygon(local, item.polygon)
		elif item is AnimatedSprite2D and item.sprite_frames:
			var texture: Texture2D = item.sprite_frames.get_frame_texture(item.animation, item.frame)
			if texture:
				var size := texture.get_size()
				inside = Rect2(item.offset - (size / 2 if item.centered else Vector2.ZERO), size).has_point(local)
		elif item is TileMapLayer:
			var cell: Vector2i = item.local_to_map(local)
			if item.get_cell_source_id(cell) >= 0:
				inside = true
		if not inside:
			continue
		var hit := {"object": _title(item), "kind": "2d", "path": str(item.get_path()), "z": item.z_index}
		var world := item.get_canvas_transform().affine_inverse() * point
		hit["point"] = [snappedf(world.x, .1), snappedf(world.y, .1)]
		if item is TileMapLayer:
			hit["cell"] = [item.local_to_map(local).x, item.local_to_map(local).y]
		# Later nodes are drawn on top at the same height.
		if best.is_empty() or hit.z >= best.z:
			best = _named(item, hit)
	return best


# ---- solid worlds: the nearest visible triangle, not the nearest collision shape

func _pick_3d(point: Vector2) -> Dictionary:
	var camera := get_viewport().get_camera_3d()
	if not camera:
		return {}
	var from := camera.project_ray_origin(point)
	var along := camera.project_ray_normal(point)
	var best := {"distance": camera.far}
	for shape: GeometryInstance3D in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		if not shape.is_visible_in_tree() or shape.get_viewport() != get_viewport() or not shape.layers & camera.cull_mask:
			continue
		# A large margin marks a sheet for effects across the whole picture.
		if shape.extra_cull_margin > 1000 or shape.transparency > .95 or shape.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		if shape is MultiMeshInstance3D and shape.multimesh and shape.multimesh.mesh:
			for index in _shown(shape.multimesh):
				if shape.multimesh.transform_format == MultiMesh.TRANSFORM_3D:
					_try(best, shape, shape.multimesh.mesh, shape.global_transform * shape.multimesh.get_instance_transform(index), from, along, index)
		elif shape is MeshInstance3D and shape.mesh:
			_try(best, shape, shape.mesh, shape.global_transform, from, along)
		elif shape is SpriteBase3D or shape is CSGShape3D or shape is Label3D:
			_try(best, shape, null, shape.global_transform, from, along)
	if not best.has("node"):
		return {}
	var node: GeometryInstance3D = best.node
	var hit := {"object": _title(node), "kind": "3d", "path": str(node.get_path()), "point": _numbers(best.point), "normal": _numbers(best.normal),
		"distance": snappedf(best.distance, .01), "size": _numbers((node.global_transform * node.get_aabb()).size)}
	if best.has("index"):
		hit["instance"] = best.index
	if best.has("exact") and not best.exact:
		hit["approximate"] = true
	var mesh: Mesh = best.get("mesh")
	if mesh and mesh.resource_path:
		hit["model"] = mesh.resource_path
	var material := _material(node, mesh, best.get("face", -1))
	if material:
		hit["material"] = material
	var script := _nearest_script(node)
	if script:
		hit["built_by"] = script
	return _named(node, hit)


## Faces are numbered through all surfaces in order.
func _material(node: GeometryInstance3D, mesh: Mesh, face: int) -> String:
	if not mesh or face < 0:
		return ""
	var used: Material = node.material_override
	for surface in mesh.get_surface_count():
		if used:
			break
		var arrays := mesh.surface_get_arrays(surface)
		var indexes: Variant = arrays[Mesh.ARRAY_INDEX]
		var faces: int = (indexes.size() if indexes else arrays[Mesh.ARRAY_VERTEX].size()) / 3
		if face < faces:
			used = node.get_active_material(surface) if node is MeshInstance3D else mesh.surface_get_material(surface)
			break
		face -= faces
	if not used:
		return ""
	if used.resource_name:
		return used.resource_name
	if used is BaseMaterial3D and used.albedo_texture and used.albedo_texture.resource_path:
		return used.albedo_texture.resource_path
	return used.resource_path


func _shown(multi: MultiMesh) -> int:
	return multi.instance_count if multi.visible_instance_count < 0 else multi.visible_instance_count


func _try(best: Dictionary, node: GeometryInstance3D, mesh: Mesh, place: Transform3D, from: Vector3, along: Vector3, index := -1) -> void:
	if is_zero_approx(place.basis.determinant()):
		return
	var back := place.affine_inverse()
	var start := back * from
	var direction := (back.basis * along)
	var box := mesh.get_aabb() if mesh else node.get_aabb()
	var animated: bool = node is MeshInstance3D and node.skin and node.get_node_or_null(node.skeleton) is Skeleton3D
	if animated:
		box = box.grow(box.get_longest_axis_size() * .5)
	if not box.grow(.001).has_point(start) and box.intersects_ray(start, direction) == null:
		return
	var solid := _solid(node, mesh, animated)
	var exact: bool = solid != null
	var face := -1
	var normal := -along
	var where: Variant = null
	if solid:
		var touch := solid.intersect_ray(start, direction.normalized())
		if touch.is_empty():
			return
		where = touch.position
		face = touch.get("face_index", -1)
		normal = place.basis.inverse().transposed() * touch.normal
	else:
		where = box.intersects_ray(start, direction)
	if where == null:
		return
	var point: Vector3 = place * where
	var distance := from.distance_to(point)
	if (point - from).dot(along) <= 0 or distance >= best.distance:
		return
	best.merge({"node": node, "mesh": mesh, "point": point, "distance": distance, "exact": exact, "face": face, "normal": normal.normalized()}, true)
	best.erase("index")
	if index >= 0:
		best["index"] = index


func _solid(node: GeometryInstance3D, mesh: Mesh, animated: bool) -> TriangleMesh:
	if animated:
		var posed: Mesh = node.bake_mesh_from_current_skeleton_pose()
		return posed.generate_triangle_mesh() if posed else null
	if not mesh:
		return node.generate_triangle_mesh() if node is SpriteBase3D else null
	if not _triangles.has(mesh):
		_triangles[mesh] = mesh.generate_triangle_mesh()
	return _triangles[mesh]


# ---- names

## The nearest name a person gave. Godot writes generated names with @ and class names with a number.
func _title(node: Node) -> String:
	var current := node
	while current and current != get_tree().root:
		if current.has_meta("playtest_name"):
			return str(current.get_meta("playtest_name"))
		var own := str(current.name)
		if not own.begins_with("@") and own.rstrip("0123456789") != current.get_class():
			var script := _nearest_script(node).get_file().get_basename()
			return script if current == get_tree().current_scene and current != node and script else own
		current = current.get_parent()
	return node.get_class()


func _nearest_script(node: Node) -> String:
	var current := node
	while current:
		var script: Script = current.get_script()
		if script and script.resource_path:
			return script.resource_path
		current = current.get_parent()
	return ""


func _named(node: Node, hit: Dictionary) -> Dictionary:
	if describe.is_valid():
		hit.merge(describe.call(node, hit), true)
	return hit


func _numbers(value: Vector3) -> Array:
	return [snappedf(value.x, .01), snappedf(value.y, .01), snappedf(value.z, .01)]
