# Attached to the single-player dealer by the local builder.
var femme: Sprite3D
var femme_anchor: Node3D
var femme_texture: ImageTexture
var femme_clip := 14
var femme_elapsed := 0.0
var femme_hold := 0.0
var femme_last := ""
var femme_idle := 14
var femme_arrived := false
var femme_folder := FEMME_PATH
var femme_voice := AudioStreamPlayer.new()
var femme_rng := RandomNumberGenerator.new()
var femme_cooldown := 0.0
var femme_pending := ""
var femme_expiry := 0.0
var femme_seated := false
var femme_quiet := 0.0
var femme_pause := 5.0
var femme_next_chat := "chat"
const FEMME_LINES = FEMME_VOICE_BANK
const FEMME_REACTIONS = ["hurt", "sick", "miss", "hit", "surprise", "win"]

func femme_sound(track:String) -> AudioStreamWAV:
	var path = (femme_folder + "../voice/" + track + ".pcm").simplify_path()
	if not FileAccess.file_exists(path):
		return null
	var sound = AudioStreamWAV.new()
	sound.format = AudioStreamWAV.FORMAT_16_BITS
	sound.mix_rate = 24000
	sound.data = FileAccess.get_file_as_bytes(path)
	return sound

func femme_say(event:String):
	if not femme_voice.is_inside_tree():
		return
	if femme_voice.playing or femme_cooldown > 0:
		# Keep only a recent cue. A turn announcement must not displace a result.
		if event in FEMME_REACTIONS or not FEMME_REACTIONS.has(femme_pending):
			femme_pending = event
			femme_expiry = 1.5 if event in FEMME_REACTIONS else 0.9
		return
	femme_pending = ""
	var pools = GlobalVariables.femme_pools
	var recent = GlobalVariables.femme_recent
	if not pools.has(event) or pools[event].is_empty():
		pools[event] = FEMME_LINES[event].duplicate()
	var pool = pools[event]
	var candidates = []
	for track in pool:
		if not recent.has(track):
			candidates.append(track)
	if candidates.is_empty():
		candidates = pool
	var selected = candidates[femme_rng.randi_range(0, candidates.size()-1)]
	var sound = femme_sound(selected)
	if sound == null:
		return
	pool.erase(selected)
	recent.append(selected)
	if recent.size() > 12:
		recent.pop_front()
	femme_voice.stream = sound
	femme_voice.play()
	femme_caption(event, sound.get_length())
	femme_cooldown = sound.get_length() + 0.3
	femme_quiet = 0.0
	femme_pause = femme_rng.randf_range(4.0, 6.0)

func femme_update_voice(delta:float):
	femme_cooldown = maxf(0.0, femme_cooldown - delta)
	femme_expiry -= delta
	if femme_expiry <= 0:
		femme_pending = ""
	if femme_voice.playing or femme_cooldown > 0:
		return
	if not femme_pending.is_empty():
		femme_say(femme_pending)
		return
	if not femme_seated or roundManager.health_player <= 0 or roundManager.health_opponent <= 0:
		femme_quiet = 0.0
		return
	femme_quiet += delta
	if femme_quiet >= femme_pause:
		femme_say(femme_next_chat)
		femme_next_chat = "challenge" if femme_next_chat == "chat" else "chat"

func _ready():
	camera.femme_cursor = roundManager.cursor
	femme_rng.randomize()
	add_child(femme_voice)
	femme_voice.volume_db = -2.0
	femme_anchor = dealermesh_normal.get_parent().get_parent().get_parent().get_parent()
	femme = Sprite3D.new()
	femme.name = "FemmeSoule"
	femme.pixel_size = 0.039
	femme.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	femme.shaded = false
	femme.modulate = Color(0.86, 0.77, 0.78)
	femme.layers = dealermesh_normal.layers
	add_child(femme)
	femme.top_level = true
	if not femme_frame(0):
		femme.queue_free()
		set_process(false)
		return
	dealermesh_normal.hide()
	roundManager.animator_dealer.animation_started.connect(femme_arrival)
	animator_shotgun.animation_started.connect(femme_action)
	animator_dealerHands.animation_started.connect(femme_action)
	print("Femme Soule loaded: ", femme_anchor.get_path())

func femme_arrival(action):
	if action == &"dealer return to table":
		femme_seated = true
		femme_idle = 14
		femme_play(31 if not femme_arrived else 17, 1.6)
		femme_say("return" if femme_arrived else "hello")
		femme_arrived = true
	elif action == &"hide dealer" or action == &"dealer fly away":
		femme_seated = false
		if not FEMME_REACTIONS.has(femme_pending):
			femme_pending = ""
	if action == &"dealer fly away":
		femme_play(50, 2.3)

func femme_action(action):
	if action == &"dealer death medicine":
		femme_say("sick")
		femme_play(45, 3.5)
		return
	var reactions = {"enemy shoot player":23, "enemy shoot self":19,
		"player shoot dealer":22, "player shoot self":15,
		"dealer check handcuffs":27, "dealer break cuffs":54}
	if reactions.has(str(action)):
		femme_play(reactions[str(action)], 2.0)
		match str(action):
			"enemy shoot player": femme_say("aim")
			"enemy shoot self": femme_say("risk")
			"dealer check handcuffs": femme_say("cuffs")
			"dealer break cuffs": femme_say("relief")

func femme_play(clip:int, duration:float):
	match clip:
		48: femme_say("choice")
		29: femme_say("final")
		49: femme_say("challenge")
	femme_clip = clip
	femme_elapsed = 0.0
	femme_hold = duration

func femme_result(target, live):
	if target == "dealer":
		femme_say("hurt" if live else "miss")
		femme_play(50 if live else 28, 1.8)
	elif not live:
		femme_say("surprise")
		femme_play(20, 1.5)
	elif roundManager.health_player <= roundManager.currentShotgunDamage:
		femme_say("win")
		femme_play(64, 3.0)
	else:
		femme_say("hit")
		femme_play(54, 1.7)

func femme_item(item, is_dealer):
	match item:
		"beer": femme_say("drink" if is_dealer else "toast")
		"cigarettes": femme_say("relief" if is_dealer else "doubt")
		"handcuffs", "handsaw": femme_say("threat" if is_dealer else "cuffs")
		"magnifying glass", "burner phone": femme_say("inspect")
		"adrenaline", "inverter", "expired medicine": femme_say("trick" if is_dealer else "doubt")
	var theirs = {"beer":38, "magnifying glass":22, "cigarettes":18,
		"expired medicine":44, "handcuffs":62, "handsaw":23,
		"burner phone":21, "adrenaline":53, "inverter":63}
	var ours = {"beer":34, "magnifying glass":24, "cigarettes":16,
		"expired medicine":20, "handcuffs":27, "handsaw":65,
		"burner phone":26, "adrenaline":67, "inverter":66}
	var clip = (theirs if is_dealer else ours).get(item, 14)
	if item == "beer":
		if is_dealer:
			if roundManager.health_opponent == 1:
				clip = 39
			elif roundManager.health_opponent == 2:
				clip = 42
		elif roundManager.health_player > 2:
			clip = 32
	if clip == 39:
		femme_play(39, 3.55)
		return
	femme_play(clip, 3.1 if clip in [38,42] else 1.55)

func femme_frame(index:int) -> bool:
	var key = str(femme_clip) + "/" + str(index)
	if key == femme_last:
		return true
	var frame = Image.load_from_file(femme_folder + key + ".png")
	if frame == null or frame.is_empty():
		return false
	if femme_texture == null:
		femme_texture = ImageTexture.create_from_image(frame)
		femme.texture = femme_texture
	else:
		femme_texture.update(frame)
	femme_last = key
	return true

func _process(delta):
	femme_tick_caption(delta)
	femme_update_voice(delta)
	if not is_instance_valid(femme_anchor):
		return
	femme.global_position = femme_anchor.global_position + Vector3(0,-2.05,0.44)
	femme_elapsed += delta
	if femme_clip == 32 and femme_elapsed >= 1.0:
		femme_play(33, 0.55)
	if femme_elapsed >= femme_hold:
		var next = femme_idle
		if femme_idle == 14 and roundManager.health_opponent == 1:
			next = 25
		elif femme_idle == 14 and femme_clip == 14 and femme_elapsed >= 4.0:
			femme_play(30, 2.0)
			return
		if femme_clip != next:
			femme_play(next, 0.0)
	var count = FEMME_COUNTS[femme_clip]
	var tick = int(femme_elapsed * 24.0)
	if femme_hold == 0.0:
		tick %= count
	elif count < 20:
		tick = int(femme_elapsed * count / femme_hold)
	femme_frame(min(tick, count - 1))
