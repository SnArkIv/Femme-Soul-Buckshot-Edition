# GlobalVariables survives scene changes, so a rematch gets a different greeting.
var femme_text_rng := RandomNumberGenerator.new()
var femme_text_indices := {}

func femme_line(key: String) -> String:
	var options = FEMME_TEXT[key]
	var index = femme_text_indices.get(key, -1)
	if index < 0:
		index = femme_text_rng.randi_range(0, options.size() - 1)
	femme_text_indices[key] = (index + 1) % options.size()
	return options[index]
