# How the Code Works

A guided walk through the program: how it is organised, what data it
passes around, what every module does, and what happens between a mouse
click and the board being redrawn.

Related documents:
- `MODULES.md`: a table of every function and its status.
- `MOVES.md`: every chess move and the rules behind it.
- `REQUIREMENTS.md`: the numbered requirements (FR-, EH-, TR-, ...).

> **Status:** every module is **built** (2026-11-10) and the game is
> fully playable. This guide explains what the code does. (Sections 6
> and 8 describe how the engine was built up from outlines.)

---

## Contents

1. [Running it](#1-running-it)
2. [The big picture: layers](#2-the-big-picture-layers)
3. [The three shared data structures](#3-the-three-shared-data-structures)
4. [Module by module](#4-module-by-module)
5. [The journey of one click](#5-the-journey-of-one-click)
6. [How unbuilt code fails safely](#6-how-unbuilt-code-fails-safely)
7. [Where the required Python features are used](#7-where-the-required-python-features-are-used)
8. [Building the rest](#8-building-the-rest)

---

## 1. Running it

```
pip install -r requirements.txt        # installs pygame-ce
python main.py                         # opens the game window
```

`main.py` is the whole entry point:

```python
from chessgame.gui import run

def main():
    run()

if __name__ == "__main__":
    main()
```

The `if __name__ == "__main__"` guard means the game only starts when the
file is run directly, not when another file imports it.

---

## 2. The big picture: layers

The code is split into small modules, each with one job, stacked in
layers:

```
main.py          starts the program
   ↓
gui.py           the window: drawing, mouse, Esc key     (only file using pygame)
   ↓
interface.py     what each click or button means         (returns messages)
   ↓
game.py          the game state: find and make moves
   ↓
rules.py         check, legal moves, castling, checkmate, stalemate
   ↓
moves.py         how each piece moves
   ↓
board.py         create and inspect the 8×8 board
   ↓
constants.py     fixed tables (directions, symbols, pawn rules ...)
```

**The one rule:** a module only imports from layers *below* it. So
`constants.py` imports nothing and `main.py` sits on top of everything.
This means there are no circular imports, and every layer can be
written and tried without the ones above it.

**Why split it like this?**

- **Trying things out:** only `gui.py` touches the screen. Everything
  else takes values and returns values, so you can call
  `rules.is_in_check(board, "b")` in a Python shell, with no window.
- **Finding bugs:** a wrong rook move must be in `moves.py`; a wrong
  status message must be in `interface.py`.
- **Teamwork:** different people can build different modules at once.
- **Swapping the interface:** the game was first a terminal program. When
  it moved to pygame, only the top two layers changed; the engine below
  was untouched.

---

## 3. The three shared data structures

Every module works with the same three structures. Once you know these,
the rest of the code is easy to read.

### The board: a list of 8 lists

```python
board = [
    ["r", "n", "b", "q", "k", "b", "n", "r"],   # row 0 = rank 8
    ["p", "p", "p", "p", "p", "p", "p", "p"],   # row 1 = rank 7
    [".", ".", ".", ".", ".", ".", ".", "."],   # row 2 = rank 6
    ...
    ["P", "P", "P", "P", "P", "P", "P", "P"],   # row 6 = rank 2
    ["R", "N", "B", "Q", "K", "B", "N", "R"],   # row 7 = rank 1
]
```

- Each square holds one character. **Upper case is White**, lower case is
  Black, and `"."` is an empty square. `K` king, `Q` queen, `R` rook,
  `B` bishop, `N` knight, `P` pawn.
- A square is `(row, col)`. **Row 0 is rank 8** (the board is stored
  top-down, the way it is drawn) and **column 0 is file a**. So `e2` is
  `(6, 4)` and `board[6][4]` is `"P"`.

### A move: a dictionary

```python
{"from": (6, 4), "to": (4, 4), "piece": "P", "captured": ".",
 "special": "double_push"}
```

- `captured` is the piece taken (or `"."`). It is recorded when the move
  is created, so nothing has to work it out again later.
- `special` is `None` for ordinary moves. Four kinds of move need extra
  work and say so here: `"double_push"`, `"en_passant"`, `"promotion"` and
  `"castle"`.

### The game state: a dictionary

```python
state = {
    "board": [...],                                   # the 8x8 board
    "turn": "w",                                      # "w" or "b"
    "castling": {"K": True, "Q": True, "k": True, "q": True},
    "en_passant": None,                               # or (row, col)
    "captured": [],                                   # letters taken
}
```

The board alone is not enough to know which moves are legal. You also
need whose turn it is, whether each side may still castle (K/Q = White
king/queen side, k/q = Black), and whether en passant is possible right
now. So all of it travels together.

The state does not keep a list of the moves played: nothing needs it
now that there is no undo, move list or saving.

---

## 4. Module by module

### `constants.py` (built)

Every fixed value is defined once here, so it can never get out of sync
between files. The most important idea is that **movement is stored as
data, not code**:

```python
STRAIGHT = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIAGONAL = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
DIRECTIONS = {
    "N": [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
          (1, -2), (1, 2), (2, -1), (2, 1)],
    "B": DIAGONAL,
    "R": STRAIGHT,
    "Q": STRAIGHT + DIAGONAL,
    "K": STRAIGHT + DIAGONAL,
}
```

Each pair is a (row change, column change). A queen moves in the rook's
directions plus the bishop's. Instead of writing separate code for every
piece, the move code just loops over these lists.

Other tables:

| Name | What it holds |
|------|---------------|
| `EMPTY`, `WHITE`, `BLACK`, `BOARD_SIZE` | `"."`, `"w"`, `"b"`, `8` |
| `FILES`, `RANKS` | `"abcdefgh"` and `"87654321"`: index = column / row |
| `PAWN_DIRECTION` | `{w: -1, b: +1}`: White pawns go up the rows, Black down |
| `PAWN_START_ROW`, `PROMOTION_ROW` | where pawns may double-push / promote |
| `ROOK_CORNERS` | each rook's starting square → the castling right it controls |
| `CASTLING_KEYS`, `HOME_ROW` | which rights belong to each side; each king's row |
| `SYMBOLS`, `PIECE_NAMES`, `COLOUR_NAMES` | ♔ symbols and readable names |
| `SLIDING_PIECES`, `PROMOTION_CHOICES` | `"BRQ"` and `"QRBN"` |

### `board.py` (built)

`create_board` builds the starting position row by row from
`BACK_RANK`:

```python
def create_board():
    board = []
    board.append([piece.lower() for piece in BACK_RANK])   # row 0
    board.append(["p"] * BOARD_SIZE)                        # row 1
    for _ in range(4):
        board.append([EMPTY] * BOARD_SIZE)                  # rows 2-5
    board.append(["P"] * BOARD_SIZE)                        # row 6
    board.append(list(BACK_RANK))                           # row 7
    return board
```

`list(BACK_RANK)` makes a copy, so changing the board can never change the
constant.

**Outlined helpers**, used by almost everything else:

| Function | Plan |
|----------|------|
| `on_board(row, col)` | both numbers between 0 and 7 |
| `piece_colour(piece)` | `"."` → `None`, upper case → `"w"`, else `"b"` |
| `piece_type(piece)` | `piece.upper()`: `"n"` and `"N"` are both a knight |
| `copy_board(board)` | `[row[:] for row in board]` (see below) |
| `find_king(board, colour)` | nested loop over rows and columns until the king is found |

Why `copy_board` matters: in Python, `copy = board` does **not** copy, it
gives a second name for the same lists. Even `board[:]` only copies the
outer list and still shares the eight rows. The rules engine tries moves
on copies, so it needs a real copy of every row.

### `moves.py` (built)

This module works out where each piece *could* go: the right shape, on
the board, not onto your own piece. These are called **pseudo-legal**
moves, because they might still leave your own king in check. `rules.py`
filters them afterwards.

The centrepiece is the **recursive** function `ray_moves`, used by
rooks, bishops and queens. It steps one square, then decides:

```python
def ray_moves(board, row, col, d_row, d_col, colour):
    next_row, next_col = row + d_row, col + d_col
    if not on_board(next_row, next_col):
        return []                                  # base case: edge
    piece = board[next_row][next_col]
    if piece == EMPTY:
        return [(next_row, next_col)] + ray_moves(
            board, next_row, next_col, d_row, d_col, colour)
    if piece_colour(piece) != colour:
        return [(next_row, next_col)]              # capture, then stop
    return []                                      # blocked by own piece
```

*(This sketch follows the docstring's plan; the real body is still to be
written.)*

For a rook on a1 looking up the a-file with an enemy pawn on a5, the
calls pile up (a2, a3, a4, a5) and then hand their lists back:
`[a5]` → `[a4, a5]` → `[a3, a4, a5]` → `[a2, a3, a4, a5]`.

The other functions:

| Function | Job |
|----------|-----|
| `create_move` | builds the move dictionary |
| `step_moves` | knights and kings: one step in each direction |
| `pawn_attack_squares` | the two diagonal squares a pawn attacks |
| `get_attacked_squares` | the squares a piece attacks (used to detect check) |
| `get_pawn_moves` | pushes, double push, captures, en passant, promotion |
| `get_piece_moves` | picks the right function for any piece |
| `apply_move` | returns a **new** board with the move played |

`apply_move` never changes the board it is given. It copies the board,
lifts the piece, and handles the special cases: removing the captured
pawn in en passant, swapping the pawn for the chosen piece on promotion,
and moving the rook as well when castling.

### `rules.py` (built): the heart of the project

The most important function is `get_legal_moves`, and its idea is simple:

```
for each move the piece could make (pseudo-legal moves + castling):
    play it on a copy of the board          (apply_move)
    if my own king is now attacked:         (is_in_check)
        throw the move away
```

That single rule handles pins, stepping the king into check, having to
escape check, and accidentally opening a line to your own king, all
without any special cases.

The functions build on each other in order:

| Function | Builds on |
|----------|-----------|
| `opponent(colour)` | `"w"` ↔ `"b"` |
| `is_square_attacked(board, square, by)` | nested loop over every enemy piece, asking `get_attacked_squares` |
| `is_in_check(board, colour)` | `find_king` + `is_square_attacked` |
| `can_castle_side`, `get_castling_moves` | rook home, squares empty, king not in check, squares crossed not attacked |
| `get_candidate_moves(state, row, col)` | piece moves + castling |
| `get_legal_moves(state, row, col)` | candidates that don't expose the king |
| `get_all_legal_moves(state, colour)` | every legal move for a side |
| `has_legal_moves` | at least one? |
| `is_checkmate` / `is_stalemate` | in check / not in check, and no legal moves |
| `get_game_status(state)` | `"checkmate"`, `"stalemate"`, `"check"` or `"ongoing"` |

These functions take the whole `state`, not just the board, because
castling and en passant depend on what happened earlier in the game.

### `game.py` (built)

This is the only module that **changes** the game state; everything below
it just reads and answers.

- **`new_game()`** returns a fresh state dictionary (the one shown in
  section 3).
- **`find_legal_move(state, start, end)`** returns the legal move
  dictionary from `start` to `end`, or `None`. It is a **lookup**, not a
  check: the window only marks legal squares and only lets the side to
  move select a piece, but it keeps just the target squares, so this
  finds the full move (with `special` and `captured`) in
  `rules.get_legal_moves` whose `"to"` is `end`.
- **`make_move(state, move, promotion)`** is the only place a move is
  actually played. It applies the move, records any capture, updates the
  castling rights and en passant square, and switches the turn. It
  returns nothing: the window simply redraws the board.
- **`update_castling_rights`** and **`update_en_passant`** keep those
  parts of the state correct after each move.

### `interface.py` (built): the click and button logic

This decides what each action means, but it **never draws or prints**.
Every function returns a **result dictionary**:

```python
{"state": ...,        # the game state to use from now on
 "messages": [...],   # text for the message box
 "promotion": None,   # (start, end) if a piece must be chosen
 "played": False}     # was a move made?
```

The main functions:

- **`try_move(state, start, end, promotion=None)`** is called when a
  player clicks a marked target square. It calls `find_legal_move`,
  asks for a promotion piece if one is needed, and otherwise calls
  `make_move`. There are no "illegal move" messages: only legal squares
  can be clicked, so a `None` from `find_legal_move` just does nothing:

  ```python
  move = find_legal_move(state, start, end)
  if move is None:
      return new_result(state)
  if move["special"] == "promotion" and promotion is None:
      result = new_result(state, ["Choose a piece to promote to."])
      result["promotion"] = (start, end)
      return result
  ```

- **`button_command(state, name)`** runs a button: `new` or `help`.
- **`status_lines(state)`** gives *"White to move."*, *"White is in
  check!"*, *"Checkmate! Black wins."* or *"Stalemate! The game is a
  draw."*
- **`legal_targets`** says where a clicked piece may go, and
  **`captured_by`** says which pieces each side has taken.

### `gui.py` (built): the pygame window

This is the only module that imports pygame. It does three things:
**remember**, **react** and **draw**.

**Remember:** everything the window needs between frames is in one
dictionary, created by `new_ui()`:

```python
{"state": new_game(),   # the game itself
 "selected": None,      # the piece the player clicked
 "targets": [],         # its legal moves, to mark on the board
 "promotion": None,     # waiting for a Q/R/B/N choice?
 "messages": [...],     # the message log
 "running": True}
```

**React:** the main loop runs about 30 times a second:

```python
while ui["running"]:
    for event in pygame.event.get():
        handle_event(ui, event)      # clicks, keys, closing the window
    draw(screen, fonts, ui)          # redraw everything
    pygame.display.flip()            # show the new frame
    clock.tick(FPS)
```

- A click on the board goes to `click_board`. The first click selects a
  piece and asks `interface.legal_targets` where it can go. The second
  click calls `interface.try_move`.
- A click on a button (New or Help) goes to
  `press_button`, which calls `interface.button_command`.
- **Esc** cancels a selection or the promotion picker. It is the only
  key the window uses.
- While a promotion is waiting, clicks only go to the Q/R/B/N picker.

**Draw:** every frame is drawn from scratch from `ui`:

- `draw_board`: the squares, the selected piece, dots for legal moves
  (rings for captures), a red square for a king in check, the pieces and
  the a–h / 1–8 labels.
- `draw_panel`: whose turn it is, the status, captured pieces, the
  buttons and the messages.
- `draw_promotion`: the piece picker over a darkened board.

Pieces are drawn from **images**: the "cburnett" set (GPLv2+, credits
in `chessgame/assets/pieces/CREDITS.md`). `load_piece_images` loads
`wK.png` ... `bP.png` once, when the window opens, using the dictionary
`PIECE_IMAGE_FILES` (piece letter → file name), and scales them to the
square size and to the small size used for captured pieces.

If an image is missing, `draw_piece` falls back to Unicode chess
symbols (drawn twice: the solid symbol in the piece's colour, then the
outline symbol on top, so white pieces have an edge), and if no font
has chess symbols, to a circle with a letter. So the game never
crashes over a missing picture.

---

## 5. The journey of one click

What happens when White clicks the e2 pawn and then e4, once the engine
is built:

```
1. gui.handle_event         mouse click at pixel (404, 560)
2. gui.square_at            → square (6, 4), the e2 pawn
3. gui.click_board          nothing selected yet → select (6, 4)
4. interface.legal_targets  → rules.get_legal_moves(state, 6, 4)
5.   rules.get_candidate_moves → moves.get_piece_moves → get_pawn_moves
                              → e3 (push) and e4 (double push)
6.   each one: moves.apply_move on a copy, rules.is_in_check? → no
7. gui draws dots on e3 and e4

8. second click → square (4, 4), e4
9. interface.try_move       → game.find_legal_move → the e2-e4 move
10. game.make_move          apply, update en passant to e3, switch
                            turn to Black
11. result: no messages, played = True
12. gui.apply_result        stores the new state
13. next frame: draw()      board shows the pawn on e4, "Black to move."
```

---

## 6. How unbuilt code fails safely

Every outline function ends with:

```python
raise NotImplementedError("moves.ray_moves")
```

The text is the function's name. A safety net in the window catches
this exception.

**In the window:** `gui.safely` wraps every call into the engine:

```python
def safely(ui, function, *args):
    try:
        return function(*args)
    except NotImplementedError as error:
        add_messages(ui, [interface.not_built_message(error)])
        return None
```

So clicking a piece today shows *"Not built yet (needs
rules.get_legal_moves). See MODULES.md."* in the message box, and the game
keeps running. Drawing code uses `quietly` instead, which skips unbuilt
parts (like the red check square) without adding a message every
frame.

As each function is written, its "not built yet" message disappears and
the feature starts working, with no other changes needed.

---

## 7. Where the required Python features are used

| Feature | Where |
|---------|-------|
| **Lists** (TR-01) | the 8×8 board; legal moves, captured pieces and messages |
| **Dictionaries** (TR-02) | `DIRECTIONS`, `SYMBOLS`, `PIECE_IMAGE_FILES`, the move dictionary, the game state, the result dictionary, the window's `ui` |
| **Strings** (TR-03) | piece letters (`piece.isupper()`, `piece.upper()`), `FILES`/`RANKS` labels, the status messages |
| **Nested iteration** (TR-04) | `find_king`, `is_square_attacked`, `get_all_legal_moves`, drawing the board |
| **Recursion** (TR-05) | `moves.ray_moves` |

---

## 8. Building the rest

The engine is built bottom-up, in the same order as the layers:

1. `board.py` helpers
2. `moves.py`: every piece moves. **Interim demo target.**
3. `rules.py`: check, legality, castling, game end. Clicking a piece
   shows its legal moves once `get_legal_moves` works.
4. `game.py`: moves can be played in the window. **Final demo.**

For each function: read its docstring plan, replace the `raise` line with
real code, try it (in a Python shell, or in the window once enough is
built), and change its status from ⬜ to ✅ in `MODULES.md`. There are
no automated tests; `REQUIREMENTS.md` Section 8 lists what to check by
hand.
