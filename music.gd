# These functions are added to GlobalVariables, which persists across scenes.
var femme_losses := 0
const FEMME_ENDLESS = [[7, 10, 13], [8, 15, 18], [9, 14, 20]]

func femme_batch_music(batch:int, revived:bool, endless:bool, victories:int) -> int:
	if endless:
		return FEMME_ENDLESS[victories % FEMME_ENDLESS.size()][batch]
	if revived:
		return [12, 5, 6][batch]
	return [3, 2, 4][batch]

func femme_heaven_music() -> int:
	var track = [16, 11, 19][femme_losses % 3]
	femme_losses += 1
	return track

func femme_music(track:int, original:AudioStream) -> AudioStream:
	var path = FEMME_MUSIC_DIR + str(track) + ".mp3"
	if not FileAccess.file_exists(path):
		return original
	var song = AudioStreamMP3.new()
	song.data = FileAccess.get_file_as_bytes(path)
	if song.get_length() <= 0:
		return original
	song.loop = true
	print("Femme music ", track, " duration ", song.get_length())
	return song
