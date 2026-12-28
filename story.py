from common_classes import *
from state import People, Places, Routes, Scenes, player


Places["Intro"] = Place(
	name = "Intro",
	story = [
		Display(
			speaker = Person("James"),
			textToDisplay = "How are you doing?",
		),
		Display(speaker = People['Neville'],
			textToDisplay = (
				"Doing fine"
				"How about yourself?"
			),
		),
		Display(speaker = People['James'],
			textToDisplay = (
				"Doing well"
			),
		),
	],
)
