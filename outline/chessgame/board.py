"""Creating, copying and inspecting the 8x8 board.

Status: outline. Functions that raise NotImplementedError are still
to be written; create_board is already built so the window can show
a board. The board is drawn on screen by gui.py.
"""

from .constants import (
    BACK_RANK, BLACK, BOARD_SIZE, EMPTY, WHITE,
)


# ---------------------------------------------------------------------
# Board setup (built: the UI needs a board to display)
# ---------------------------------------------------------------------

def create_board():
    """Return a new board (list of 8 lists) in the starting position. FR-01
    """
    board = []
    board.append([piece.lower() for piece in BACK_RANK])
    board.append(["p"] * BOARD_SIZE)
    for _ in range(4):
        board.append([EMPTY] * BOARD_SIZE)
    board.append(["P"] * BOARD_SIZE)
    board.append(list(BACK_RANK))
    return board


# ---------------------------------------------------------------------
# Board helpers
# ---------------------------------------------------------------------

def copy_board(board):
    """Return an independent copy of the board.

    Plan: build a new list containing a copy of each row (row[:]), so
    changing the copy never changes the original.
    """
    raise NotImplementedError("board.copy_board")


def on_board(row, col):
    """Return True if (row, col) is inside the 8x8 board. FR-17

    Plan: both row and col must be between 0 and BOARD_SIZE - 1.
    """
    raise NotImplementedError("board.on_board")


def piece_colour(piece):
    """Return WHITE, BLACK, or None for an empty square.

    Plan: EMPTY -> None; upper-case letter -> WHITE; otherwise BLACK.
    """
    raise NotImplementedError("board.piece_colour")


def piece_type(piece):
    """Return the upper-case piece letter, e.g. 'n' -> 'N'.

    Plan: str.upper() (EMPTY stays EMPTY).
    """
    raise NotImplementedError("board.piece_type")


def find_king(board, colour):
    """Return the (row, col) of the given side's king, or None.

    Plan (nested iteration):
        1. Work out the king letter: 'K' for White, 'k' for Black.
        2. Loop over every row, and inside that every column.
        3. Return the square as soon as the king letter is found.
    """
    raise NotImplementedError("board.find_king")
