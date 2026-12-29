###Persons
#James
.name "James"
#Neville
.name "Neville"
###Places
#Intro
:Display
.speaker Person("James")
.textToDisplay "How are you doing?"
::Neville
Doing fine
How about yourself?
::James
Doing well

% --- To rewrite into .story ---
%
% Persons["System"] = Person("???", speechColor="light_grey")  # Narrator
% Display(
%    "WHAT IS YOUR NAME?:n:SPEAK, HUMAN.",
%    speaker=Persons["System"],
%    lull=False,
%).do(None, None)
%player_name = TakesInput().get_user_input().strip() or "Human"
%
%Persons["System"] = Person("???", speechColor="light_grey")
%player.name = player_name
%
%# Quick placeholder scene
%Scenes["intro"] = Scene(
%    [
%        Display("WHAT IS YOUR NAME?:n:SPEAK, HUMAN.", speaker=Persons["System"]),
%        # Get some way to get the players name here.
%        Display(f"GREETINGS, {player.name}"),
%        Display(f"GREETINGS, {player.name.upper()}.", speaker=Persons["System"]),
%        Display(
%            "Three feelings wait at the edge of the dark. Which one do you take?",
%            lull=False,
%        ),
%        Choice(
%            thingsToDo=[
%                [
%                    Display(
%                        "You let sorrow in.",
%                        lull=False,
%                    ),
%                    Favor(Aspect.SORROW),
%                ],
%                [
%                    Display(
%                        "You take anger by the hand.",
%                        lull=False,
%                    ),
%                    Favor(Aspect.ANGER),
%                ],
%                [
%                    Display(
%                        "You choose happiness.",
%                        lull=False,
%                    ),
%                    Favor(Aspect.HAPPINESS),
%                ],
%                [
%                    Display(
%                        "You refuse all three. The dark does not mind.",
%                        lull=False,
%                    ),
%                    Display("You walk on with no aspect at all."),
%                ],
%            ],
%            textToDisplay="Which aspect answers?",
%            toDoDisplayText=[
%                "Sorrow",
%                "Anger",
%                "Happiness",
%                "Refuse them all",
%            ],
%        ),
%    ]
%)

