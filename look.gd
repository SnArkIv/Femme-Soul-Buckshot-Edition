# Use the gameplay camera itself so MouseRaycast follows every turn.
var femme_cursor: CursorManager
var femme_target := Vector2.ZERO
var femme_angle := Vector2.ZERO
var femme_socket := ""
var femme_held := false
var femme_from := Vector2.ZERO
var femme_return := 1.0

func femme_release():
	if femme_held:
		femme_held = false
		femme_from = femme_angle
		femme_return = 0.0
		femme_target = Vector2.ZERO

func _notification(what):
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		femme_release()

func femme_can_look() -> bool:
	return activeSocket in ["home", "briefcase", "enemy items"] and moving and elapsed >= dur and is_instance_valid(femme_cursor) and femme_cursor.cursor_visible and not femme_cursor.controller_active and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and not get_tree().paused

func _input(event):
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		if event.pressed and femme_can_look():
			femme_held = true
			femme_target = femme_angle
		else:
			femme_release()
		return
	if femme_held and event is InputEventMouseMotion:
		if not (event.button_mask & MOUSE_BUTTON_MASK_RIGHT):
			femme_release()
			return
		var change = event.relative * (85.0 / maxf(1.0, cam.get_viewport().get_visible_rect().size.y))
		femme_target.x = clampf(femme_target.x - change.x, -20, 20)
		var pitch = socketArray[activeIndex].rot.x
		femme_target.y = clampf(femme_target.y - change.y, maxf(-12, minf(0, -78 - pitch)), maxf(0, -6 - pitch))

func femme_look(delta):
	if femme_socket != activeSocket or not moving or elapsed < dur:
		femme_held = false
		femme_return = 1.0
		femme_socket = activeSocket
		femme_target = Vector2.ZERO
		femme_angle = Vector2.ZERO
		return
	if not femme_can_look():
		femme_release()
	if femme_held:
		femme_angle = femme_angle.lerp(femme_target, 1.0 - exp(-17.0 * delta))
	elif femme_return < 1.0:
		femme_return = minf(1.0, femme_return + delta / 0.38)
		femme_angle = femme_from * (1.0 - smoothstep(0.0, 1.0, femme_return))
	if femme_angle.length_squared() < 0.0001:
		femme_angle = Vector2.ZERO
		return
	var base = socketArray[activeIndex].rot
	cam.rotation_degrees = Vector3(base.x + femme_angle.y, base.y + femme_angle.x, base.z)
