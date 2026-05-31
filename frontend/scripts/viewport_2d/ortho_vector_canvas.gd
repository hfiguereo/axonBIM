# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
extends Control

## Lienzo 2D en Godot para segmentos devueltos por ``draw.ortho_snapshot``. El trazo modelo usa **X/Y**
## en el datum del nivel base; la conversión píxel→mundo no depende de la cámara 3D (solo del snapshot y pan/zoom aquí).

const _WORLD_EPS: float = 1e-9

var _lines_px: Array = []
var _opening_lines_px: Array = []
var _opening_arcs_px: Array = []
var _bounds_uv: Array = []
var _map_width_px: int = 0
var _map_height_px: int = 0
var _map_margin_px: int = 24
var _line_color: Color = Color(0.82, 0.88, 0.97, 0.95)
var _opening_line_color: Color = Color(0.95, 0.62, 0.28, 0.98)
var _line_shadow: Color = Color(0.14, 0.20, 0.28, 0.65)
var _bg_color: Color = Color(0.11, 0.115, 0.138, 1.0)
var _pan_px: Vector2 = Vector2.ZERO
var _zoom: float = 1.0
var _dragging_pan: bool = false
var _last_mouse_pos: Vector2 = Vector2.ZERO
var _show_sheet_overlay: bool = false
var _sheet_overlay: Dictionary = {}

const _SHEET_OVERLAY_PAD_PX: float = 28.0
const _SHEET_FRAME_COLOR: Color = Color(0.72, 0.78, 0.88, 0.92)
const _SHEET_DRAWING_FILL: Color = Color(0.18, 0.34, 0.58, 0.10)
const _SHEET_DRAWING_BORDER: Color = Color(0.38, 0.62, 0.95, 0.55)
const _SHEET_TITLE_FILL: Color = Color(0.55, 0.42, 0.18, 0.14)
const _SHEET_TITLE_BORDER: Color = Color(0.92, 0.72, 0.32, 0.72)
const _SHEET_LABEL_COLOR: Color = Color(0.78, 0.84, 0.94, 0.88)
const _SHEET_VALUE_COLOR: Color = Color(0.95, 0.97, 1.0, 0.96)

const _MIN_ZOOM: float = 0.25
const _MAX_ZOOM: float = 8.0
const _ZOOM_STEP: float = 1.08


func clear_snapshot() -> void:
	_lines_px.clear()
	_opening_lines_px.clear()
	_opening_arcs_px.clear()
	_bounds_uv.clear()
	_map_width_px = 0
	_map_height_px = 0
	queue_redraw()


func set_sheet_overlay(spec: Dictionary, enabled: bool) -> void:
	_show_sheet_overlay = enabled and not spec.is_empty()
	_sheet_overlay = spec.duplicate(true) if _show_sheet_overlay else {}
	queue_redraw()


func sheet_overlay_enabled() -> bool:
	return _show_sheet_overlay


## Metadatos del último ``draw.ortho_snapshot`` (inverso de ``_fit_to_pixels`` en Python).
func set_uv_mapping(bounds_uv: Array, width_px: int, height_px: int, margin_px: int) -> void:
	_bounds_uv = bounds_uv.duplicate()
	_map_width_px = maxi(1, width_px)
	_map_height_px = maxi(1, height_px)
	_map_margin_px = maxi(0, margin_px)
	queue_redraw()


func has_valid_uv_mapping() -> bool:
	return _bounds_uv.size() >= 4 and _map_width_px > 0 and _map_height_px > 0


func set_snapshot(lines_px: Array, opening_lines_px: Array = [], opening_arcs_px: Array = []) -> void:
	_lines_px = lines_px
	_opening_lines_px = opening_lines_px
	_opening_arcs_px = opening_arcs_px
	queue_redraw()


func reset_view_transform() -> void:
	_pan_px = Vector2.ZERO
	_zoom = 1.0
	queue_redraw()


func zoom_factor() -> float:
	return _zoom


func handle_input(event: InputEvent) -> bool:
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event
		if mb.button_index == MOUSE_BUTTON_MIDDLE:
			_dragging_pan = mb.pressed
			_last_mouse_pos = mb.position
			return true
		if mb.pressed and (mb.button_index == MOUSE_BUTTON_WHEEL_UP or mb.button_index == MOUSE_BUTTON_WHEEL_DOWN):
			var wheel_factor: float = maxf(absf(mb.factor), 1.0)
			var zf: float = pow(_ZOOM_STEP, wheel_factor)
			if mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
				zf = 1.0 / zf
			_zoom_at_screen_point(mb.position, zf)
			queue_redraw()
			return true
	elif event is InputEventMouseMotion:
		var mm: InputEventMouseMotion = event
		if _dragging_pan:
			_pan_px += mm.relative
			_last_mouse_pos = mm.position
			queue_redraw()
			return true
	return false


func _zoom_at_screen_point(screen_pos: Vector2, zoom_factor: float) -> void:
	"""Escala en espacio snapshot (origen arriba-izq) anclando el punto bajo el cursor."""
	var anchor: Vector2 = (screen_pos - _pan_px) / _zoom
	var new_zoom: float = clampf(_zoom * zoom_factor, _MIN_ZOOM, _MAX_ZOOM)
	if is_equal_approx(new_zoom, _zoom):
		return
	_zoom = new_zoom
	_pan_px = screen_pos - anchor * _zoom


func _screen_to_local_untransformed(screen_pos: Vector2) -> Vector2:
	return (screen_pos - _pan_px) / _zoom


func to_snapshot_space(screen_pos: Vector2) -> Vector2:
	return _screen_to_local_untransformed(screen_pos)


## Convierte posición en el control a coordenadas ``(u,v)`` del plano proyectado (mundo, eje según ``view``).
## Debe alinearse con ``src/axonbim/handlers/draw.py::_fit_to_pixels``.
func to_projected_world_uv(screen_pos: Vector2) -> Vector2:
	var sp: Vector2 = to_snapshot_space(screen_pos)
	if not has_valid_uv_mapping():
		return Vector2(INF, INF)
	var min_u: float = float(_bounds_uv[0])
	var min_v: float = float(_bounds_uv[1])
	var max_u: float = float(_bounds_uv[2])
	var max_v: float = float(_bounds_uv[3])
	var span_u: float = maxf(max_u - min_u, _WORLD_EPS)
	var span_v: float = maxf(max_v - min_v, _WORLD_EPS)
	var w_px: float = float(_map_width_px)
	var h_px: float = float(_map_height_px)
	var margin: float = float(_map_margin_px)
	var inner_w: float = maxf(1.0, w_px - margin * 2.0)
	var inner_h: float = maxf(1.0, h_px - margin * 2.0)
	var scale_px_per_m: float = minf(inner_w / span_u, inner_h / span_v)
	var off_x: float = margin + (inner_w - span_u * scale_px_per_m) * 0.5
	var off_y: float = margin + (inner_h - span_v * scale_px_per_m) * 0.5
	var u: float = min_u + (sp.x - off_x) / scale_px_per_m
	var v: float = min_v + (h_px - sp.y - off_y) / scale_px_per_m
	return Vector2(u, v)


func _apply_transform(p: Vector2) -> Vector2:
	return p * _zoom + _pan_px


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), _bg_color, true)
	_draw_background_grid()
	if _show_sheet_overlay:
		_draw_sheet_overlay()
	if _lines_px.is_empty() and _opening_lines_px.is_empty() and _opening_arcs_px.is_empty():
		if not _show_sheet_overlay:
			return
	_draw_line_batch(_lines_px, _line_color)
	_draw_line_batch(_opening_lines_px, _opening_line_color)
	_draw_opening_arcs()


func _draw_line_batch(batch: Array, color: Color) -> void:
	for row in batch:
		if not (row is Array) or row.size() < 4:
			continue
		var x1: float = float(row[0])
		var y1: float = float(row[1])
		var x2: float = float(row[2])
		var y2: float = float(row[3])
		var p1: Vector2 = _apply_transform(Vector2(x1, y1))
		var p2: Vector2 = _apply_transform(Vector2(x2, y2))
		var w: float = maxf(1.2, 1.4 * _zoom)
		draw_line(p1 + Vector2(0.7, 0.7), p2 + Vector2(0.7, 0.7), _line_shadow, w + 0.4, true)
		draw_line(p1, p2, color, w, true)


func _draw_opening_arcs() -> void:
	var w: float = maxf(1.2, 1.4 * _zoom)
	for row in _opening_arcs_px:
		if not (row is Array) or row.size() < 5:
			continue
		var center: Vector2 = _apply_transform(Vector2(float(row[0]), float(row[1])))
		var radius: float = float(row[2]) * _zoom
		if radius < 0.5:
			continue
		var start_world: float = float(row[3])
		var end_world: float = float(row[4])
		# Eje Y del snapshot está invertido respecto al plano UV mundo.
		var start_screen: float = -end_world
		var end_screen: float = -start_world
		draw_arc(center, radius, start_screen, end_screen, 24, _opening_line_color, w, true)


func _draw_background_grid() -> void:
	var major_step_px: float = 80.0 * _zoom
	var minor_step_px: float = 16.0 * _zoom
	if major_step_px < 12.0:
		return
	var major_col: Color = Color(0.20, 0.26, 0.34, 0.32)
	var minor_col: Color = Color(0.18, 0.23, 0.30, 0.18)
	var origin: Vector2 = _apply_transform(Vector2.ZERO)

	var x: float = fposmod(origin.x, minor_step_px)
	while x <= size.x:
		draw_line(Vector2(x, 0.0), Vector2(x, size.y), minor_col, 1.0, true)
		x += minor_step_px
	var y: float = fposmod(origin.y, minor_step_px)
	while y <= size.y:
		draw_line(Vector2(0.0, y), Vector2(size.x, y), minor_col, 1.0, true)
		y += minor_step_px

	var x_major: float = fposmod(origin.x, major_step_px)
	while x_major <= size.x:
		draw_line(Vector2(x_major, 0.0), Vector2(x_major, size.y), major_col, 1.2, true)
		x_major += major_step_px
	var y_major: float = fposmod(origin.y, major_step_px)
	while y_major <= size.y:
		draw_line(Vector2(0.0, y_major), Vector2(size.x, y_major), major_col, 1.2, true)
		y_major += major_step_px


func _paper_fit_transform() -> Dictionary:
	var width_mm: float = float(_sheet_overlay.get("width_mm", 420.0))
	var height_mm: float = float(_sheet_overlay.get("height_mm", 297.0))
	var pad: float = _SHEET_OVERLAY_PAD_PX
	var avail_w: float = maxf(1.0, size.x - pad * 2.0)
	var avail_h: float = maxf(1.0, size.y - pad * 2.0)
	var scale_px_per_mm: float = minf(avail_w / width_mm, avail_h / height_mm)
	var paper_w_px: float = width_mm * scale_px_per_mm
	var paper_h_px: float = height_mm * scale_px_per_mm
	var origin_x: float = (size.x - paper_w_px) * 0.5
	var origin_y: float = (size.y - paper_h_px) * 0.5
	return {
		"scale_px_per_mm": scale_px_per_mm,
		"origin_x": origin_x,
		"origin_y": origin_y,
		"paper_w_px": paper_w_px,
		"paper_h_px": paper_h_px,
		"width_mm": width_mm,
		"height_mm": height_mm,
	}


func _mm_bottom_left_to_screen(mm_x: float, mm_y: float, fit: Dictionary) -> Vector2:
	var scale: float = float(fit["scale_px_per_mm"])
	var ox: float = float(fit["origin_x"])
	var oy: float = float(fit["origin_y"])
	var paper_h_px: float = float(fit["paper_h_px"])
	var height_mm: float = float(fit["height_mm"])
	var x_px: float = ox + mm_x * scale
	var y_px: float = oy + (height_mm - mm_y) * scale
	return Vector2(x_px, y_px)


func _mm_rect_bottom_left(x0: float, y0: float, x1: float, y1: float, fit: Dictionary) -> Rect2:
	var p0: Vector2 = _mm_bottom_left_to_screen(x0, y0, fit)
	var p1: Vector2 = _mm_bottom_left_to_screen(x1, y1, fit)
	return Rect2(
		Vector2(minf(p0.x, p1.x), minf(p0.y, p1.y)),
		Vector2(absf(p1.x - p0.x), absf(p1.y - p0.y)),
	)


func _draw_sheet_overlay() -> void:
	if _sheet_overlay.is_empty():
		return
	var fit: Dictionary = _paper_fit_transform()
	var width_mm: float = float(fit["width_mm"])
	var height_mm: float = float(fit["height_mm"])
	var margin_mm: float = float(_sheet_overlay.get("margin_mm", 10.0))
	var title_w_mm: float = float(_sheet_overlay.get("title_block_width_mm", 80.0))
	var paper_rect: Rect2 = Rect2(
		Vector2(float(fit["origin_x"]), float(fit["origin_y"])),
		Vector2(float(fit["paper_w_px"]), float(fit["paper_h_px"])),
	)
	draw_rect(paper_rect, Color(0.08, 0.09, 0.11, 0.35), true)
	draw_rect(paper_rect, _SHEET_FRAME_COLOR, false, 1.6)

	var drawing_area: Array = _sheet_overlay.get("drawing_area_mm", []) as Array
	if drawing_area.size() >= 4:
		var draw_rect_mm: Rect2 = _mm_rect_bottom_left(
			float(drawing_area[0]),
			float(drawing_area[1]),
			float(drawing_area[2]),
			float(drawing_area[3]),
			fit,
		)
		draw_rect(draw_rect_mm, _SHEET_DRAWING_FILL, true)
		draw_rect(draw_rect_mm, _SHEET_DRAWING_BORDER, false, 1.2)

	var tb_x0: float = width_mm - margin_mm - title_w_mm
	var tb_y0: float = margin_mm
	var tb_x1: float = width_mm - margin_mm
	var tb_y1: float = height_mm - margin_mm
	var title_rect: Rect2 = _mm_rect_bottom_left(tb_x0, tb_y0, tb_x1, tb_y1, fit)
	draw_rect(title_rect, _SHEET_TITLE_FILL, true)
	draw_rect(title_rect, _SHEET_TITLE_BORDER, false, 1.2)

	var font: Font = ThemeDB.fallback_font
	var label_fs: int = maxi(10, int(ThemeDB.fallback_font_size * 0.78))
	var value_fs: int = maxi(11, int(ThemeDB.fallback_font_size * 0.88))
	var text_x_mm: float = tb_x0 + 3.0
	var row_y_mm: float = tb_y1 - 8.0
	var scale_den: int = int(_sheet_overlay.get("scale_denominator", 100))
	var rows: Array = [
		["PROYECTO", str(_sheet_overlay.get("project_name", ""))],
		["PLANO", str(_sheet_overlay.get("sheet_title", ""))],
		["ESCALA", "1:%d" % scale_den],
		["REVISION", str(_sheet_overlay.get("revision", ""))],
		["LAMINA", str(_sheet_overlay.get("sheet_number", ""))],
	]
	var date_iso: String = str(_sheet_overlay.get("date_iso", ""))
	if not date_iso.is_empty():
		rows.append(["FECHA", date_iso])
	for row in rows:
		if not (row is Array) or row.size() < 2:
			continue
		var label_pos: Vector2 = _mm_bottom_left_to_screen(text_x_mm, row_y_mm, fit)
		var value_pos: Vector2 = _mm_bottom_left_to_screen(text_x_mm, row_y_mm - 5.0, fit)
		draw_string(font, label_pos, str(row[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, label_fs, _SHEET_LABEL_COLOR)
		draw_string(font, value_pos, str(row[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, value_fs, _SHEET_VALUE_COLOR)
		row_y_mm -= 12.0
		var line_y_mm: float = row_y_mm + 9.0
		var line_a: Vector2 = _mm_bottom_left_to_screen(tb_x0, line_y_mm, fit)
		var line_b: Vector2 = _mm_bottom_left_to_screen(tb_x1, line_y_mm, fit)
		draw_line(line_a, line_b, _SHEET_TITLE_BORDER, 0.8, true)
