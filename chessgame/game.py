"""Game state: creating a game, and finding and making moves.

Status: built. Every function is implemented.

The game state is a dictionary:
    "board"      - 8x8 list of lists
    "turn"       - WHITE or BLACK
    "castling"   - {"K": bool, "Q": bool, "k": bool, "q": bool}
    "en_passant" - (row, col) a pawn may capture onto, or None
    "captured"   - list of captured piece letters
"""

from .board import create_board  # noqa: F401
from .board import piece_colour, piece_type  # noqa: F401
from .constants import (  # noqa: F401
    CASTLING_KEYS, EMPTY, PIECE_NAMES, ROOK_CORNERS, WHITE,
)
from .moves import apply_move  # noqa: F401
from .rules import get_legal_moves, opponent  # noqa: F401


def new_game():
    """Return the state dictionary for a new game. FR-25"""
    return {
        "board": create_board(),
        "turn": WHITE,
        "castling": {"K": True, "Q": True, "k": True, "q": True},
        "en_passant": None,
        "captured": [],
    }


def find_legal_move(state, start, end):
    """The legal move dictionary from start to end, or None. FR-21

    The window only marks legal target squares, and only lets the side
    to move select a piece (FR-09), so this is a lookup, not a check:
    it finds the full move (special, captured) for the two clicked
    squares. None means "not a legal move".
    """
    for move in get_legal_moves(state, start[0], start[1]):
        if move["to"] == end:
            return move
    return None


def update_castling_rights(state, move):
    """Remove castling rights after a king or rook moves or is captured.

    Plan: a king move removes both of that side's rights; a move from or
    to a square in ROOK_CORNERS removes that corner's right.
    """
    colour = piece_colour(move["piece"])
    if piece_type(move["piece"]) == "K":
        for key in CASTLING_KEYS[colour]:  # ("K", "Q") or ("k", "q")
            state["castling"][key] = False
    for square in (move["from"], move["to"]):
        if square in ROOK_CORNERS:
            state["castling"][ROOK_CORNERS[square]] = False


def update_en_passant(state, move):
    """Set the en passant square after a two-square pawn push. FR-19

    Plan: for a "double_push" move, the square the pawn skipped over;
    for any other move, None.
    """
    if move["special"] == "double_push":
        from_row, col = move["from"]
        to_row = move["to"][0]
        state["en_passant"] = ((from_row + to_row) // 2, col)
    else:
        state["en_passant"] = None


def make_move(state, move, promotion="Q"):
    """Play a legal move, changing state in place. FR-03, FR-25

    Returns nothing: the window redraws the board and the turn.
    Plan:
        1. Replace the board with apply_move(...).
        2. Record any captured piece.
        3. Update castling rights and the en passant square.
        4. Switch the turn.
    """
    state["board"] = apply_move(state["board"], move, promotion)
    if move["captured"] != EMPTY:
        state["captured"].append(move["captured"])
    update_castling_rights(state, move)
    update_en_passant(state, move)
    state["turn"] = opponent(state["turn"])

