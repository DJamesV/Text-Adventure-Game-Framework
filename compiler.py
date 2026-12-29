import sys
from enum import Enum


class LocTreeCorruption(Exception):
    "The location tree has become corrupted and has either too many or too few items. Check to make sure you included a section heading and place."


# The triple hashtags tells the compiler what dictionary to define things under
# The double hashtag defines the name within that larger dictionary
# The single colon defines the item to put in the story list within the item withing the dictionary
# When the item doesn't accept story as a list, the only syntax used will be the syntax for options
# . (single period mark) defines options, either for dictionary items or story items

story_items = {
    "Display",
    "Image",
    "Choice",
    "Switch",
    "Flag",
    "List",
    "Lull",
    "Conditional",
}


## ----------- Defining Loc Tree Methods and Loc Types -----------
# --- Line State ---
class LineState:
    def __init__(
        self, line: str, tab_depth=0, loc_tree: list | None = None, output_str=""
    ):
        self.tab_depth = tab_depth
        self.loc_tree = loc_tree if loc_tree else []
        self.output_str = output_str
        self.line = line

    def __str__(self) -> str:
        return f"tab_depth: {self.tab_depth}\nloc_tree: {self.loc_tree}\noutput_str: {self.output_str}\nline: {self.line}"

    def print_loc_tree(self) -> str:
        loc_str = "["

        for loc in self.loc_tree:
            loc_str += str(loc)

        loc_str += "]"

        return loc_str


# --- LocTypes ---
class loc_types(Enum):
    Section = "Section"  # Like Places
    Name = "Name"  # Like "Starting Point"
    Item = "Item"  # Like Display, Image, Conditional, or Lull
    Option = "Option"  # Like story=[] or name= or color=


class LocType:
    """
    A parent class to all the various LocTypes out there. These help with determining what locations in the loc tree
    are.
    """

    def __init__(
        self,
        name: str,
        brackets: str | None = "()",
        tab_depth: int = 1,
        needs_comma: bool = True,
    ) -> None:
        self.name = name
        self.brackets = brackets
        self.tab_depth = tab_depth
        self.needs_comma = needs_comma

    def __str__(self) -> str:
        return (
            f"name: {self.name}\nbrackets: {self.brackets}\ntab_depth: {self.tab_depth}"
        )

    def __eq__(self, other) -> bool:
        """
        This equal function tests traits to see if they match. If you give a trait for the thing to compare a null value it will pass against others.
        Define your mask/trait, then check if other == mask. Some attributes cannot be handed None as their value, so their 'null' values are listed below:
        - name: ""
        - brackets: None
        - tab_depth: -1
        - needs_comma: None (may not be handed None in the init function, would need a manual override after init)
        """
        # Note: I have left it such that None for any of the arguments will match, even though they cannot be defined as
        # None in the init. This is for making masks to see if it fits different loc types.
        return (
            isinstance(other, type(self))
            and (other.name == None or other.name == "" or other.name == self.name)
            and (other.brackets == None or other.brackets == self.brackets)
            and (
                other.tab_depth == None
                or other.tab_depth == -1
                or other.tab_depth == self.tab_depth
            )
            and (other.needs_comma == None or other.needs_comma == self.needs_comma)
        )


class Section(LocType):
    def __init__(
        self,
        name: str,
        brackets: str | None = None,
        tab_depth: int = 0,
        needs_comma: bool = False,
    ) -> None:
        super().__init__(name, brackets, tab_depth, needs_comma)


class Name(LocType):
    def __init__(
        self,
        name: str,
        brackets: str | None = "()",
        tab_depth: int = 1,
        needs_comma: bool = False,
    ) -> None:
        super().__init__(name, brackets, tab_depth, needs_comma)


class Item(LocType):
    pass


class Option(LocType):
    def __init__(
        self,
        name: str,
        brackets: str | None = "[]",
        tab_depth: int = 1,
        needs_comma: bool = True,
    ) -> None:
        super().__init__(name, brackets, tab_depth, needs_comma)


# --- Loc Tree Methods ---
def pop_from_loc_tree(state: LineState) -> LineState:
    if len(state.loc_tree) == 0:
        return state

    state.tab_depth -= state.loc_tree[-1].tab_depth

    comma_str = "," if state.loc_tree[-1].needs_comma else ""

    if state.loc_tree[-1].brackets:
        state.output_str += (
            "\t" * state.tab_depth + state.loc_tree[-1].brackets[-1] + comma_str + "\n"
        )

    state.loc_tree.pop()

    return state


def pop_to_length(state: LineState, length: int) -> LineState:
    state = pop_from_loc_tree(state)
    return state if len(state.loc_tree) <= length else pop_to_length(state, length)


def pop_until_item(state: LineState, type: LocType) -> LineState:
    if len(state.loc_tree) == 0 or state.loc_tree[-1] == type:
        return state

    return pop_until_item(pop_from_loc_tree(state), type)


def append_to_loc_tree(state: LineState, insert: LocType) -> LineState:
    """
    This function (with its counterpart, pop_from_loc_tree, controls the loc_tree, which tells the compiler where it is in the story.
    The compile function has no idea where it is, so loc_tree tells it and ensures proper tab depth, commas, and other punctuation.
    """
    ## -- Section --
    if isinstance(insert, Section):
        state = pop_to_length(state, 0)
        state.loc_tree = [insert]
    ## -- Name (Place, Speaker, etc.) --
    elif isinstance(insert, Name):
        if isinstance(state.loc_tree[-1], Name) or state.loc_tree[-1] == Option(
            "", None, -1
        ):
            pop_from_loc_tree(state)
        state.loc_tree.append(insert)
        state.tab_depth += insert.tab_depth
    ## -- Item --
    elif isinstance(insert, Item):  # as in a story item
        if len(state.loc_tree) != 0 and isinstance(state.loc_tree[-1], Name):
            state.output_str += (
                "\t" * state.tab_depth + 'name = "' + state.loc_tree[-1].name + '",\n'
                "\t" * state.tab_depth + "story = [\n"
            )
            state = append_to_loc_tree(
                state, insert=Option(name="story", brackets="[]")
            )
        else:
            # this will delete until the last location in the loc tree is an Option
            state = pop_until_item(state, Option("", "[]", needs_comma=True))
        state.loc_tree.append(insert)
        state.tab_depth += insert.tab_depth
    ## -- Option --
    elif isinstance(insert, Option):
        if isinstance(state.loc_tree[-1], Option):
            state = pop_from_loc_tree(state)
        state.loc_tree.append(insert)
        state.tab_depth += insert.tab_depth

    return state


def is_direct_descendant_of(state: LineState, type: LocType):
    """
    Checks for direct descendance from the specified type, specifically if the specified type occurred within the past one or two locs.

    ### Return Values
    0 - if not descended of type
    1 - if type was the last loc
    2 - if type was the second to last loc
    """
    match len(state.loc_tree):
        case 0:
            return 0
        case 1:
            return 1 if state.loc_tree[0] == type else 0
        case _:
            if state.loc_tree[-2] == type:
                return 2
            elif state.loc_tree[-1] == type:
                return 1
            else:
                return 0


## --------- Compile Methods ---------
# --- Main Function ---
def compile(file_path_in: str, file_path_out: str):
    """
    This function will take the file path in (something.story) and file path out (presumably story.py).
    It will then read the appropriate file and write the corresponding compiled output to the output file.
    """
    with open(file_path_in) as f:
        str_to_write = "from common_classes import *\nfrom state import Persons, Places, Routes, Scenes, player\n"
        tab_depth = 0
        loc_tree = None
        state = LineState(
            line="", loc_tree=loc_tree, tab_depth=tab_depth, output_str=""
        )

        for line in f:
            state.line = line.strip()
            state.output_str = ""
            if len(state.line) > 0:
                compile_line(state)
            str_to_write += state.output_str

        state.line = ""
        state.output_str = ""
        state = pop_to_length(state, length=0)
        str_to_write += state.output_str

    with open(file_path_out, "w") as f:
        f.write(str_to_write)


def compile_line(state: LineState) -> LineState:

    state.line = state.line.strip()

    if state.line[0] == "%":
        return state

    # Checking top-down (headers, then different places/routes/people, then options/things within story)
    # If the line is a header
    if state.line[0:3] == "###":
        state = compile_header(state)
    # If the line is an item in the current dictionary (for example, Places["name"]=...)
    elif state.line[0] == "#":
        state = compile_dict_item(state)
    # If it's a Display class, specifically the speaker-specific one. Because speaker dialogue is used so often, there's
    # shorthand to write it out. Not sure if I'll do that for display-text in general.
    elif state.line[0:2] == "::":
        state = compile_name_speaks(state)
    # If it's any Class. This should accept everything from Flag to Choice. This will be the most broad one to write.
    # Planned syntax:
    # :Display
    # .indent 1
    # This is text to display
    elif state.line[0] == ":":
        state = compile_story_item(state)
    elif state.line[0] == ".":
        state = compile_option(state)
    elif state.line[0:7] == "!close":
        state = pop_from_loc_tree(state)
    elif state.line[0] in "{([])}":
        pass  # TODO: Create a new function to close brackets like that
    else:
        if state.line[0] == "\\" and len(state.line) > 1:
            state.line = state.line[1:]
        state = compile_unknown(state)

    state.output_str += "\n"
    return state


# ---------- Compile by item -------------
# NB: The general structure of these is as
# follows.
# * change loc_tree
# * add to string
# * return state


def compile_header(state) -> LineState:
    """
    This compiles a header, also known as a section. Some examples would include Places and Persons.
    All that occurs in this function is adding to the loc tree.
    """
    # --- loc_tree ---
    state = append_to_loc_tree(state, Section(state.line.strip()[3:-1]))

    # --- returning state ---
    return state


def compile_dict_item(state) -> LineState:
    """
    This compiles a dictionary item, such as a Person defined in Persons, or a Place defined in Places.
    Elsewhere, these dictionary items are referred to as Name.
    """
    # --- opening commands ---
    # Making this panic if loc_tree is at less than a length of 1
    if len(state.loc_tree) < 1:
        print("Section not defined when trying to compile a dictionary item")
        sys.exit(1)

    # --- loc tree ---
    append_to_loc_tree(state, Name(state.line[1:]))

    # --- output ---
    # This renders as something like Places["name"] = Place(
    state.output_str += f'{"\t" * (state.tab_depth - state.loc_tree[-1].tab_depth)}{state.loc_tree[0].name}s["{state.line[1:]}"] = {state.loc_tree[0].name}('

    # --- returning state ---
    return state


def compile_name_speaks(state: LineState) -> LineState:
    """
    This function is a helper function for compile_line. It compiles dialogue in the form of a Display item
    with the speaker set to the name given. This function and the corresponding text exist because dialogue is
    the most commonly written in most text adventure games, whether it be by the narrator or by the characters.
    """
    # --- loc tree ---
    append_to_loc_tree(state, Item("Display"))

    # --- output ---
    # Adds Display as an item in story, with the speaker set to the current speaker
    # Note that the speaker must be defined within Persons
    state.output_str += (
        "\t" * (state.tab_depth - state.loc_tree[-1].tab_depth)
        + f"Display(speaker = Persons['{state.line[2:]}'],"
    )

    # --- returning state ---
    return state


def compile_story_item(state: LineState) -> LineState:
    """
    This function is a helper function for compile_line that compiles a story item (i.e. Display, Lull, etc.).
    The function compile_name_speaks does a similar thing for ::Name, which does Display with the speaker set to Name.
    """

    story_item = state.line[1:]

    # --- loc tree ---
    append_to_loc_tree(state, Item(story_item))

    # --- output ---
    state.output_str += (
        "\t" * (state.tab_depth - state.loc_tree[-1].tab_depth) + f"{story_item}("
    )

    return state


def compile_option(state: LineState) -> LineState:
    """
    This function is one of the helper functions for compile lines. It compiles options, or the fields filled out for an object
    during initialization. Some examples would include textToDisplay or name.
    """
    # --- opening commands/variables ---
    # NB: state.line has already been stripped (no white space)
    opt_name = ""
    bracket_dict = {"{": "{}", "[": "[]", "(": "()"}

    # fetching the option name
    i = 1
    while i < len(state.line) and state.line[i] != " ":
        opt_name += state.line[i]
        i += 1

    # fetching the brackets, if they exist
    brackets = bracket_dict.get(state.line[-1], None)

    # --- output/loc tree ---
    if brackets:
        state = append_to_loc_tree(state, Option(opt_name, brackets))
        state.output_str += (
            "\t" * (state.tab_depth - 1) + opt_name + " = " + state.line[i + 1 :]
        )
    else:
        state.output_str += (
            "\t" * state.tab_depth + opt_name + " = " + state.line[i + 1 :] + ","
        )

    # --- returning state ---
    return state


def compile_brackets(state: LineState) -> LineState:
    # --- opening variables and commands ---
    bracket_dict = {"{": "{}", "[": "[]", "(": "()", ")": "()", "]": "[]", "}": "{}"}
    opening_brackets = "{({"
    closing_brackets = "})]"

    # --- output/loc tree ---
    if state.line[0] in opening_brackets:
        append_to_loc_tree(state, Option("", bracket_dict[state.line[0]]))
        state.output_str = (
            "\t" * (state.tab_depth - state.loc_tree[-1].tab_depth) + state.line
        )
    elif (
        state.line[0] in closing_brackets
        and state.loc_tree[-1].brackets == bracket_dict[state.line[0]]
    ):
        pop_from_loc_tree(state)
        state.output_str = "\t" * state.tab_depth + state.line
    else:
        state.output_str = "\t" * state.tab_depth + state.line

    # --- returning state ---
    return state


def compile_unknown(state: LineState) -> LineState:
    """
    This function will compile unknown texts. If it is the child or grandchild of Display, it will turn it into text by
    putting quotation marks around it for implicit concatenation. The exception will be if the bracket types are square,
    in which case it will add commas after the quotation marks.
    """

    match is_direct_descendant_of(state, Item("Display")):
        case 0:
            # changing output str (assumed no loc tree changes necessary - see compile_brackets)
            state.output_str = "\t" * state.tab_depth + state.line
        case 1:
            # adding to loc tree
            state = append_to_loc_tree(state, Option("textToDisplay", "()"))
            # changing output str
            state.output_str = "\t" * (state.tab_depth - 1) + "textToDisplay = (\n"
            state.output_str += "\t" * state.tab_depth + '"' + state.line + ' "'
        case 2:
            # changing output str (no loc tree changes necessary)
            if isinstance(last := state.loc_tree[-1], Option):
                state.output_str = "\t" * state.tab_depth + '"' + state.line + ' "'
                if last.brackets == "{}" or last.brackets == "[]":
                    state.output_str += ","
            else:
                state.output_str = "\t" * state.tab_depth + state.line

    # returning state
    return state


if __name__ == "__main__":
    compile("story.story", "story.py")
