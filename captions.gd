const FEMME_CAPTIONS = FEMME_CAPTION_BANK
var femme_label: Label
var femme_box: ColorRect
var femme_time := 0.0
var femme_duration := 0.0
var femme_indices := {}

func femme_caption(event: String, duration: float):
	var d = shellLoader.dialogue
	if not is_instance_valid(femme_label):
		femme_box = d.dialogueUI_backdrop.duplicate(0)
		femme_label = d.dialogueUI.duplicate(0)
		for node in [femme_box, femme_label]:
			for child in node.get_children():
				child.free()
			node.hide()
			node.mouse_filter = Control.MOUSE_FILTER_IGNORE
		d.dialogueUI_backdrop.add_sibling(femme_box)
		d.dialogueUI.add_sibling(femme_label)
	var options = FEMME_CAPTIONS[event]
	var i = femme_indices.get(event, femme_rng.randi_range(0, options.size()-1))
	femme_indices[event] = (i+1) % options.size()
	femme_label.text = options[i]
	femme_time = 0.0
	femme_duration = maxf(duration + 0.22, clampf(0.65 + femme_label.text.length()*0.047, 1.45, 3.6))
	femme_tick_caption(0.0)

func femme_tick_caption(delta: float):
	if not is_instance_valid(femme_label) or femme_duration <= 0:
		return
	var d = shellLoader.dialogue
	femme_time += delta
	# Existing dialogue always wins, including the tutorial and telephone.
	if d.dialogueUI.visible or femme_time >= femme_duration:
		femme_label.hide()
		femme_box.hide()
		femme_duration = 0.0
		return
	var lift = Vector2(0, -94) if roundManager.perm.description.started else Vector2.ZERO
	femme_box.position = d.dialogueUI_backdrop.position + lift
	femme_label.position = d.dialogueUI.position + lift
	femme_box.scale = d.origscale_backdrop
	femme_label.visible_characters = 1 + int(femme_time * maxf(38.0, femme_label.text.length()/0.78))
	femme_box.show()
	femme_label.show()
