"""Move generation for each piece type.

Status: built. Every function is implemented.

These functions produce *pseudo-legal* moves: moves that follow each
piece's movement pattern but are not yet checked for leaving the king in
check. The rules module filters them into fully legal moves.

A move is a dictionary:
    {"from": (row, col), "to": (row, col), "piece": "P",
     "captured": "p" or EMPTY, "special": None or one of
     "double_push", "en_passant", "promotion", "castle"}
"""

from .board import copy_board, on_board, piece_colour  # noqa: F401
from .board import piece_type  # noqa: F401
from .constants import (  # noqa: F401
    DIRECTIONS, EMPTY, PAWN_DIRECTION, PAWN_START_ROW, PROMOTION_ROW,
    SLIDING_PIECES, WHITE, BLACK,
)


def create_move(board, start, end, special=None, captured=None):
    """Build a move dictionary (see the module docstring).

    If captured is None, use whatever piece is on the end square.
    """
    if captured is None:
        captured = board[end[0]][end[1]]
    return ({"from": start, "to": end, "piece": board[start[0]][start[1]],
    "captured": captured,
    "special": special})


def ray_moves(board, row, col, d_row, d_col, colour):
    """RECURSIVELY collect the squares a sliding piece can reach. FR-16

    Used for rooks, bishops and queens.
    Plan:
        1. Step one square: (row + d_row, col + d_col).
        2. Base case: off the board -> return [].
        3. Empty square -> return [this square] + ray_moves(from here).
        4. Enemy piece -> return [this square] (capture, then stop).
        5. Own piece -> return [] (blocked).
    """
    r,c = row + d_row, col + d_col
    if not on_board(r, c):
        return []
    if board[r][c].isupper() and colour == WHITE:
        return []
    if board[r][c].islower() and colour == BLACK:
        return []
    if board[r][c].isupper() and colour == BLACK:
        return [(r,c)]
    if board[r][c].islower() and colour == WHITE:
        return [(r,c)]
    else:
        return [(r, c)] + ray_moves(board, r,c, d_row, d_col,colour)
    


def step_moves(board, row, col, directions, colour):
    """Squares reachable in one step (knight and king). FR-11, FR-15

    Plan: for each (d_row, d_col) in directions, keep the square if it
    is on the board and not occupied by one of our own pieces.
    """
    moves = []
    for d_row, d_col in directions:
        r, c = row + d_row, col + d_col
        if not on_board(r, c):
            continue                     # off the board
        if piece_colour(board[r][c]) == colour:
            continue                     # own piece
        moves.append((r, c))             # empty or enemy
    return moves



def pawn_attack_squares(row, col, colour):
    """The (up to two) diagonal squares a pawn attacks.

    Plan: one row forward (PAWN_DIRECTION[colour]), columns col-1 and
    col+1, keeping only squares on the board.
    """
    attack_squares = []
    target_row = row + PAWN_DIRECTION[colour]
    if on_board(target_row,col-1):
        attack_squares.append((target_row, col -1))
    if on_board(target_row,col+1):
        attack_squares.append((target_row, col +1))
    return attack_squares

def get_attacked_squares(board, row, col):
    """Squares attacked by the piece on (row, col). Used for check.

    Plan:
        - Pawn: pawn_attack_squares (diagonals, even if empty).
        - Bishop/rook/queen: ray_moves for each of its DIRECTIONS.
        - Knight/king: step_moves with its DIRECTIONS.
    """
    piece = board[row][col]
    if piece == EMPTY:
        return []
    colour = piece_colour(piece)
    kind = piece_type(piece)
    if kind == "P":
        return pawn_attack_squares(row, col, colour)
    if kind in SLIDING_PIECES:  # bishop, rook or queen
        squares = []
        for d_row, d_col in DIRECTIONS[kind]:
            squares.extend(ray_moves(board, row, col, d_row, d_col, colour))
        return squares
    return step_moves(board, row, col, DIRECTIONS[kind], colour)  # N, K


def get_pawn_moves(board, row, col, en_passant):
    """Pseudo-legal pawn moves. FR-10, FR-19, FR-20

    Plan:
        1. One square forward if empty.
        2. Two squares forward from PAWN_START_ROW if both are empty
           (special = "double_push").
        3. Diagonal captures of enemy pieces.
        4. Diagonal move onto the en_passant square
           (special = "en_passant"; captured pawn is beside us).
        5. Any move reaching PROMOTION_ROW gets special = "promotion".
    """
    piece = board[row][col]
    color = piece_colour(piece)
    piece = piece_type(piece)
    moves = []
    d = {}
    special = None
    next_row = row + PAWN_DIRECTION[color]
    if board[next_row][col] == EMPTY:
        if next_row == PROMOTION_ROW[color]:
            special = 'promotion'
        d = create_move(board,(row,col),(next_row,col),special)
        moves.append(d)
        if row == PAWN_START_ROW[color] and board[row + 2 * PAWN_DIRECTION[color]][col] == EMPTY:
            special = 'double_push'
            d = create_move(board,(row,col),(row + 2 * PAWN_DIRECTION[color], col),special)
            moves.append(d)
    diagonals = pawn_attack_squares(row,col, color)
    for diagonal in diagonals:
        target = board[diagonal[0]][diagonal[1]]
        if target != EMPTY and piece_colour(target) != color:
            special = None
            if diagonal[0] == PROMOTION_ROW[color]:
                special = "promotion"
            moves.append(create_move(board, (row, col), diagonal, special))
        elif diagonal == en_passant:
            captured = board[row][diagonal[1]]  # the pawn beside us
            moves.append(create_move(board, (row, col), diagonal,
                                     "en_passant", captured))
    return moves
    

    


def get_piece_moves(board, row, col, en_passant=None):
    """All pseudo-legal moves for the piece on (row, col). FR-10..FR-17

    Plan: empty square -> []; pawn -> get_pawn_moves; any other piece ->
    one move per square from get_attacked_squares.
    Castling is added by the rules module, not here.
    """
    piece = board[row][col]
    piece = piece_type(piece)
    lst = []
    if piece == 'P':
        return get_pawn_moves(board, row, col, en_passant)
    moves = get_attacked_squares(board,row,col)
    for move in moves:
        d = create_move(board, ( row, col), move)
        lst.append(d)
    return lst
            




def apply_move(board, move, promotion="Q"):
    """Return a NEW board with the move played (original unchanged).

    Plan:
        1. Copy the board; lift the piece off the from-square.
        2. En passant: also empty the captured pawn's square.
        3. Promotion: replace the pawn with the chosen piece
           (upper case for White, lower case for Black).
        4. Castling: also move the rook (h-file -> f-file for king side,
           a-file -> d-file for queen side).
        5. Put the piece on the to-square and return the new board.
    """
    board_copy = copy_board(board)
    st_row, st_col = move["from"]
    to_row, to_col = move["to"]
    piece = board_copy[st_row][st_col]
    board_copy[st_row][st_col] = EMPTY
    if move["special"] == "en_passant":
        # The captured pawn is beside us: our start row, the target column.
        board_copy[st_row][to_col] = EMPTY
    elif move["special"] == "promotion":
        if piece_colour(piece) == WHITE:
            piece = promotion.upper()
        else:
            piece = promotion.lower()
    elif move["special"] == "castle":
        if to_col == 6:  # king side: rook h -> f
            rook_from, rook_to = 7, 5
        else:  # queen side: rook a -> d
            rook_from, rook_to = 0, 3
        board_copy[to_row][rook_to] = board_copy[to_row][rook_from]
        board_copy[to_row][rook_from] = EMPTY
    board_copy[to_row][to_col] = piece
    return board_copy
