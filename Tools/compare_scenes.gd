extends SceneTree
# Lists what differs between two scenes, object by object, so hand edits are not lost in Godot's reformatting.
# Godot --headless --path Game --script ../Tools/compare_scenes.gd -- res://Old.tscn res://New.tscn
var count := 0
func val(v, depth := 0) -> String:
	if v is Resource:
		if v.resource_path != "" and (not "::" in v.resource_path or not ".tscn" in v.resource_path): return v.resource_path
		if depth > 3: return "deep"
		var s: String = v.get_class()
		for p in v.get_property_list():
			if p.usage & PROPERTY_USAGE_STORAGE and not p.name in ["resource_path","resource_name","resource_local_to_scene","resource_scene_unique_id","script"]: s += "|%s=%s" % [p.name, val(v.get(p.name), depth + 1)]
		return s
	if v is Node: return "node"
	if v is Object: return "object"
	if v is float: return str(snappedf(v, .001))
	if v is Vector3: return str(v.snapped(Vector3.ONE * .001))
	if v is Color: return v.to_html()
	if v is Transform3D: return str([v.basis.x.snapped(Vector3.ONE*.001), v.basis.y.snapped(Vector3.ONE*.001), v.basis.z.snapped(Vector3.ONE*.001), v.origin.snapped(Vector3.ONE*.001)])
	if v is Array: return str(v.map(func(q): return val(q, depth + 1)))
	return str(v)
func dump(p: String) -> Dictionary:
	var l = load(p).instantiate(); var d := {}
	for n in [l] + l.find_children("*", "Node", true, false):
		var e := {"groups": str(n.get_groups())}
		for q in n.get_property_list():
			if q.usage & PROPERTY_USAGE_STORAGE and not q.name in ["rotation","quaternion","basis","unique_id","scene_file_path"]: e[q.name] = val(n.get(q.name)); count += 1
		d[str(l.get_path_to(n))] = e
	l.free(); return d
func _initialize():
	var paths := OS.get_cmdline_user_args()
	var a := dump(paths[0]); var b := dump(paths[1])
	for k in a: if not k in b: print("GONE ", k)
	for k in b:
		if not k in a: print("NEW ", k); continue
		for p in b[k]: if a[k].get(p) != b[k][p]: print("DIFF ", k, " ", p, " ", str(a[k].get(p)).left(160), " -> ", b[k][p].left(160))
	print("COMPARED nodes ", a.size(), " ", b.size(), " values ", count); quit()
