import sys

sys.path.append("../")
from compiler import *


def test_basic_compile():
    # TODO: Organize these more cleanly into different tests to more easily see what breaks
    # Currently tests the file top-down, going from headers, to dictionary items, to story items
    # Would it be best to test that the python can be run by the game? Because I may change the syntax I desire for
    # each. It could be better to define an __eq__ trait for the Place class and then, after having it write the python,
    # attempt to assert whether the written definition is equivalent to the existing one.
    outputs = []
    state = LineState("###Places")
    state = compile_line(state)
    state.line = "#Home"
    outputs.append(state.output_str)
    state.output_str = ""
    state = compile_line(state)
    state.line = "::James"
    outputs.append(state.output_str)
    state.output_str = ""
    state = compile_line(state)
    state.line = '.color "magenta"'
    outputs.append(state.output_str)
    state.output_str = ""
    state = compile_line(state)
    outputs.append(state.output_str)

    # Tests basic header functionality,
    # where headers as the defining if something should be defined under Places, Persons, Routes, or other
    # assert state.loc_tree == ["Places"], (
    #     "Headers don't get compiled correctly into the location tree"
    # )
    assert outputs[0] == "\n", "New lines are added incorrectly or not added"
    assert outputs[1] == 'Places["Home"] = Place(\n', (
        "Places no longer get defined correctly"
    )
    assert (
        outputs[2]
        == "\tname = \"Home\",\n\tstory = [\n\t\tDisplay(speaker = Persons['James'],\n"
    ), "Story items no longer get defined correctly"

    assert outputs[3] == '\t\t\tcolor = "magenta",\n', (
        "Options no longer get defined correctly"
    )

    for output in outputs:
        print(output, end="")

    print("All tests passed!")


if __name__ == "__main__":
    test_basic_compile()
