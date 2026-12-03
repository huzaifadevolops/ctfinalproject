"""Logic behind the pygame window: what each click and button means.

Status: built. Every function here returns values (messages are plain
strings) and never draws or prints; gui.py shows the results. Keeping the
logic out of the drawing code keeps gui.py about drawing only.

Commands that rely on engine functions that are still outlines raise
NotImplementedError; gui.py turns that into a "not built yet" message.

A result is a dictionary:
    "state"      - the game state to use from now on
    "messages"   - list of strings to show the players
    "promotion"  - (start, end) if a promotion piece must be chosen
    "played"     - True if a move was made
"""

from .constants import (
    BLACK, COLOUR_NAMES, EMPTY, WHITE,
)
from .game import find_legal_move, make_move, new_game
from .rules import get_game_status, get_legal_moves

HELP_LINES = [
    "Click a piece to see its legal moves, then click a marked square.",
    "Click the piece again, or press Esc, to cancel.",
    "New: start a new game.",
]


def new_result(state, messages=None):
    """A result dictionary with nothing special to report."""
    return {"state": state, "messages": messages or [],
            "promotion": None, "played": False}


def not_built_message(error):
    """Message shown when an action needs a function not yet written."""
    return ("Not built yet (needs " + str(error) + "). See MODULES.md.")


def safe_game_status(state):
    """get_game_status, or None while the rules engine is not built."""
    try:
        return get_game_status(state)
    except NotImplementedError:
        return None


def status_lines(state):
    """Lines describing the position: check, game over, whose turn. FR-05"""
    status = safe_game_status(state)
    player = COLOUR_NAMES[state["turn"]]
    if status == "checkmate":
        winner = COLOUR_NAMES[BLACK if state["turn"] == WHITE else WHITE]
        return ["Checkmate! " + winner + " wins.", "Press New to play again."]
    if status == "stalemate":
        return ["Stalemate! The game is a draw.", "Press New to play again."]
    if status == "check":
        return [player + " is in check!", player + " to move."]
    return [player + " to move."]


def captured_by(state, by_colour):
    """Letters of the pieces captured by one side. FR-29"""
    pieces = []
    for piece in state["captured"]:
        captured_by_white = piece.islower()
        if captured_by_white == (by_colour == WHITE):
            pieces.append(piece)
    return pieces


def is_movers_piece(state, square):
    """True if the side to move has a piece on square. FR-09"""
    piece = state["board"][square[0]][square[1]]
    if piece == EMPTY:
        return False
    return piece.isupper() == (state["turn"] == WHITE)


def legal_targets(state, square):
    """Squares the piece on square may move to (may be empty). FR-26"""
    return [move["to"] for move in
            get_legal_moves(state, square[0], square[1])]


def try_move(state, start, end, promotion=None):
    """Play start -> end for the side to move. FR-06, FR-09, FR-20

    The window only calls this for a marked (legal) target square, so
    there are no "illegal move" messages; if the move is somehow not
    legal, nothing happens.
    If the move is a promotion and no piece was chosen yet, nothing is
    played and result["promotion"] asks the window to offer a choice.
    """
    move = find_legal_move(state, start, end)
    if move is None:
        return new_result(state)
    if move["special"] == "promotion" and promotion is None:
        result = new_result(state, ["Choose a piece to promote to."])
        result["promotion"] = (start, end)
        return result
    make_move(state, move, promotion or "Q")
    result = new_result(state)
    result["played"] = True
    return result


def button_command(state, name):
    """Run the action for one of the window's buttons. FR-32

    name is "new" or "help".
    """
    if name == "help":
        return new_result(state, list(HELP_LINES))
    if name == "new":
        return new_result(new_game(), ["Started a new game."])
    return new_result(state, ["Unknown button: " + name])
