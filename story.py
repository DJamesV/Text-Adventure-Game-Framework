from common_classes import *
from state import People, Places, Routes, Scenes, player


Places["Intro"] = Place(
	name = "Intro",
	story = [
		Display(
			speaker = Person("James"),
			textToDisplay = "How are you doing?",
		),
	],
)
