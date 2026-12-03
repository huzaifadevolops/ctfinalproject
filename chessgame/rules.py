"""Chess rules: attacks, check, castling, legal moves and game end.

Status: built. Every function is implemented.

Functions here take a game-state dictionary (see game.new_game) so they
can see castling rights and the en passant square.
"""

from .board import find_king, piece_colour, piece_type  # noqa: F401
from .constants import (  # noqa: F401
    BLACK, BOARD_SIZE, CASTLING_KEYS, EMPTY, HOME_ROW, WHITE,
)
from .moves import apply_move, create_move  # noqa: F401
from .moves import get_attacked_squares, get_piece_moves  # noqa: F401


def opponent(colour):
    """Return the other side's colour (WHITE <-> BLACK)."""
    if colour == WHITE:
        return BLACK
    return WHITE


def is_square_attacked(board, square, by_colour):
    """Return True if any piece of by_colour attacks the square.

    Plan (nested iteration): loop over every row and column; for each
    piece of by_colour, check whether square is in
    get_attacked_squares for that piece.
    """
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if piece_colour(board[row][col]) != by_colour:
                continue
            if square in get_attacked_squares(board, row, col):
                return True
    return False


def is_in_check(board, colour):
    """Return True if the given side's king is attacked. FR-22

    Plan: find_king, then is_square_attacked by the opponent.
    """
    king_square = find_king(board, colour)
    return is_square_attacked(board, king_square, opponent(colour))


def can_castle_side(board, colour, rook_col, empty_cols, safe_cols):
    """Check one castling side for the conditions in FR-18.

    Plan: the rook must be on its home square, every column in
    empty_cols must be empty, and no column in safe_cols may be
    attacked by the opponent.
    """
    row = HOME_ROW[colour]
    if piece_type(board[row][rook_col]) != "R" or piece_colour(board[row][rook_col]) != colour:
        return False
    for col in empty_cols:
        if board[row][col] != EMPTY:
            return False
    for col in safe_cols:
        if is_square_attacked(board, (row, col), opponent(colour)):
            return False
    return True 
    
        


def get_castling_moves(board, colour, castling_rights):
    """Return the castling moves currently available to a side. FR-18

    Plan:
        1. The king must be on its home square and not in check.
        2. King side: right still held, f and g empty and safe.
        3. Queen side: right still held, b, c and d empty; c and d safe.
        4. Each castling move is the king's move with special="castle".
    """
    moves = []
    row = HOME_ROW[colour]
    if piece_type(board[row][4]) != "K" or is_in_check(board, colour):
        return [] 
    king_side, queen_side = CASTLING_KEYS[colour]
    if castling_rights[king_side] and can_castle_side(board, colour, 7, [5, 6], [5, 6]):
        moves.append(create_move(board, (row, 4), (row, 6), "castle"))
    if castling_rights[queen_side] and can_castle_side(board, colour, 0, [1, 2, 3], [2, 3]):
        moves.append(create_move(board, (row, 4), (row, 2), "castle"))
    return moves
def get_candidate_moves(state, row, col):
    """Pseudo-legal moves for one piece, plus castling for kings."""
    board = state["board"]
    piece = board[row][col]
    moves = get_piece_moves(board, row, col , state["en_passant"])
    if piece_type(piece) == "K":
        moves += get_castling_moves(board, piece_colour(piece), state["castling"])
    return moves 


def get_legal_moves(state, row, col):
    """Fully legal moves for the piece on (row, col). FR-21, FR-26

    Plan: for each candidate move, play it on a copy of the board with
    apply_move and keep it only if the mover's king is NOT in check.
    """
    board = state["board"]
    moves =  get_candidate_moves(state, row, col)
    colour = piece_colour(state["board"][row][col])
    legal_moves = []
    for move in moves:
        dummy_board = apply_move(state["board"], move)
        if is_in_check(dummy_board, colour):
            continue
        legal_moves.append(move)
    return legal_moves
        
    


def get_all_legal_moves(state, colour):
    """Every legal move for one side.

    Plan (nested iteration): loop over all squares; for each piece of
    the given colour, add its get_legal_moves.
    """
    moves = []
    board = state["board"]
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if piece_colour(board[row][col]) == colour:
                moves.extend(get_legal_moves(state, row, col))
    return moves 


def has_legal_moves(state, colour):
    """Return True if the side has at least one legal move."""
    if len(get_all_legal_moves(state,colour)) > 0:
        return True 
    return False


def is_checkmate(state, colour):
    """In check and no legal moves. FR-23"""
    if not has_legal_moves(state, colour) and is_in_check(state["board"], colour):
        return True
    return False


def is_stalemate(state, colour):
    """Not in check but no legal moves. FR-24"""
    if not has_legal_moves(state, colour) and not is_in_check(state["board"], colour):
        return True 
    return False


def get_game_status(state):
    """Return 'checkmate', 'stalemate', 'check' or 'ongoing'.

    Always describes the side whose turn it is (state["turn"]).
    """
    color = state["turn"]
    if is_checkmate(state, color):
        return 'checkmate'
    if is_stalemate(state, color):
        return 'stalemate'
    if is_in_check(state["board"], color):
        return 'check'
    return 'ongoing'