"""Creating, copying and inspecting the 8x8 board.

Status: built. Every function is implemented. The board is drawn on
screen by gui.py.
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
    copy = []
    for row in board:
        row_copy = list(row)
        copy.append(row_copy)
    return copy

def on_board(row, col):
    """Return True if (row, col) is inside the 8x8 board. FR-17

    Plan: both row and col must be between 0 and BOARD_SIZE - 1.
    """
    return (row >= 0 and row <= BOARD_SIZE -1 and col >= 0 and col <= BOARD_SIZE - 1)


def piece_colour(piece):
    """Return WHITE, BLACK, or None for an empty square.

    Plan: EMPTY -> None; upper-case letter -> WHITE; otherwise BLACK.
    """
    if piece == '.':
        return None
    if piece.isupper():
        return WHITE
    return BLACK


def piece_type(piece):
    """Return the upper-case piece letter, e.g. 'n' -> 'N'."""
    return piece.upper()


def find_king(board, colour):
    """Return the (row, col) of the given side's king, or None.

    Plan (nested iteration):
        1. Work out the king letter: 'K' for White, 'k' for Black.
        2. Loop over every row, and inside that every column.
        3. Return the square as soon as the king letter is found.
    """
    color_hash = {BLACK: 'k', WHITE: 'K'}
    for i in range(len(board)):
        for j in range(len(board[i])):
            if board[i][j] == color_hash[colour]:
                return (i, j)
