from common_classes import *
from state import Persons, Places, Routes, Scenes, player

Persons["James"] = Person(
    name="James",
)
Persons["Neville"] = Person(
    name="Neville",
)

Places["Intro"] = Place(
    name="Intro",
    story=[
        Display(
            speaker=Person("James"),
            textToDisplay="How are you doing?",
        ),
        Display(
            speaker=Persons["Neville"],
            textToDisplay=("Doing fineHow about yourself?"),
        ),
        Display(
            speaker=Persons["James"],
            textToDisplay=("Doing well"),
        ),
    ],
)
