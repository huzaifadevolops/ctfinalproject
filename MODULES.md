# Program Modules

This file explains what every module in the project does. Update it
whenever a module is added, removed or changes its job (see `CLAUDE.md`).

**Current status:** every module is **built** (2026-11-10) and the game
is fully playable in the window. The move generator was checked against
the standard published "perft" move counts (start position to depth 4,
and four harder test positions covering castling, en passant, pins and
promotion), and all counts match.

---

## Folder Layout

```
ctfinalproject/
├── main.py                 Entry point: python main.py
├── requirements.txt        pygame-ce (the only non-standard library)
├── chessgame/              The game package
│   ├── __init__.py         Package description
│   ├── constants.py        Shared constants and lookup dictionaries
│   ├── board.py            Board creation, helpers and text form
│   ├── moves.py            Move patterns for each piece (recursion here)
│   ├── rules.py            Check, legal moves, castling, game end
│   ├── game.py             Game state, finding and making moves
│   ├── interface.py        What each click or button means (no drawing)
│   ├── gui.py              The pygame window: drawing and the mouse
│   └── assets/pieces/      Piece images (PNG + SVG source), CREDITS.md, GPL-2.0.txt
├── outline/                Unsolved copy to fill in: same files, but the
│                           29 engine functions in board/moves/rules/game
│                           only have docstrings + plans and raise
│                           NotImplementedError (see outline/README.md)
├── video/                  ~36-minute motion-graphic explainer of this outline
│   ├── explainer.html      The animation (open in a browser to preview)
│   ├── js/                 engine.js + one script per part of the video
│   ├── render.py           Renders it to MP4 in segments (Edge + ffmpeg)
│   ├── chapters.txt        Chapter timestamps
│   └── outline_explainer.mp4
├── CLAUDE.md               Project instructions + original proposal
├── REQUIREMENTS.md         Numbered requirements (FR-, EH-, TR-, ...)
├── MOVES.md                Every chess move and how the code handles it
├── CODE_GUIDE.md           Walkthrough of how the code works
├── MODULES.md              This file
└── PROMPTS.md              Log of every prompt given to Claude
```

## How the Modules Depend on Each Other

Each module only imports from modules above it in this list, so there
are no circular imports:

```
constants      (no imports)
   ↓
board          uses constants
   ↓
moves          uses board, constants
   ↓
rules          uses moves, board, constants
   ↓
game           uses rules, moves, board, constants
   ↓
interface      uses game, rules (returns messages)
   ↓
gui            uses interface, board, game (the only module that draws or
               reads the mouse/keyboard, and the only one using pygame)
   ↓
main.py        calls gui.run()
```

---

## Shared Data Formats

**Board**: an 8x8 list of lists of single-character strings.
Upper case is White (`K Q R B N P`), lower case is Black (`k q r b n p`),
`.` is an empty square. Coordinates are `(row, col)`: row 0 is rank 8 and
col 0 is file a. So `a8 = (0, 0)`, `e2 = (6, 4)`, `h1 = (7, 7)`.

**Move**: a dictionary.
```python
{"from": (6, 4), "to": (4, 4), "piece": "P", "captured": ".",
 "special": "double_push"}   # or None, "en_passant", "promotion", "castle"
```

**Game state**: a dictionary.
```python
{"board": [...], "turn": "w",
 "castling": {"K": True, "Q": True, "k": True, "q": True},
 "en_passant": None,          # or the (row, col) a pawn can capture onto
 "captured": []}              # captured piece letters
```

---

## Module by Module

### `main.py`: Entry Point  ✅ built
Starts the program by calling `gui.run()`, which opens the window.

### `constants.py`: Shared Constants  ✅ built
Holds every fixed value so it is defined once. These are the
**dictionaries** required by the proposal:
- `DIRECTIONS`: movement directions for each piece type.
- `SYMBOLS`: piece letter → Unicode display symbol.
- `PIECE_NAMES`, `COLOUR_NAMES`: letters/colours → readable names.
- Pawn tables: `PAWN_DIRECTION`, `PAWN_START_ROW`, `PROMOTION_ROW`.
- Castling tables: `ROOK_CORNERS`, `CASTLING_KEYS`, `HOME_ROW`.

### `board.py`: The Board  ✅ built
Creates and inspects the board (**lists**, **nested iteration**,
**strings**). The board is drawn on screen by `gui.py`.

| Function | Status | Job |
|----------|--------|-----|
| `create_board()` | ✅ | Starting position as an 8x8 list of lists |
| `copy_board(board)` | ✅ | Independent copy of the board |
| `on_board(row, col)` | ✅ | Is the square inside the board? |
| `piece_colour(piece)` | ✅ | `"w"`, `"b"` or `None` |
| `piece_type(piece)` | ✅ | Upper-case letter, e.g. `n` → `N` |
| `find_king(board, colour)` | ✅ | Locate a king with nested loops |

### `moves.py`: Piece Movement  ✅ built
Generates **pseudo-legal** moves: moves that follow each piece's pattern,
before checking whether they leave the king in check. Contains the
**recursive** function required by the proposal.

| Function | Job |
|----------|-----|
| `create_move(...)` | Builds a move dictionary |
| `ray_moves(board, row, col, d_row, d_col, colour)` | **Recursive**: steps one square at a time along a direction until the edge or a piece |
| `step_moves(...)` | One-step moves for knight and king |
| `pawn_attack_squares(...)` | The two diagonals a pawn attacks |
| `get_attacked_squares(...)` | Squares a piece attacks (used for check) |
| `get_pawn_moves(...)` | Pushes, double push, captures, en passant, promotion |
| `get_piece_moves(...)` | Pseudo-legal moves for any piece |
| `apply_move(board, move)` | Returns a **new** board with the move played (handles en passant, promotion and castling's rook move) |

### `rules.py`: The Rules Engine  ✅ built
The core of the project. Decides which moves are actually legal and when
the game is over (**nested iteration** over the board).

| Function | Job |
|----------|-----|
| `opponent(colour)` | `"w"` ↔ `"b"` |
| `is_square_attacked(board, square, by)` | Does any enemy piece attack this square? |
| `is_in_check(board, colour)` | Is this side's king attacked? |
| `can_castle_side(...)` / `get_castling_moves(...)` | All castling conditions |
| `get_candidate_moves(state, row, col)` | Piece moves + castling |
| `get_legal_moves(state, row, col)` | Candidates that don't leave own king in check |
| `get_all_legal_moves(state, colour)` | Every legal move for a side |
| `has_legal_moves`, `is_checkmate`, `is_stalemate` | Game-end checks |
| `get_game_status(state)` | `"checkmate"`, `"stalemate"`, `"check"` or `"ongoing"` |

### `game.py`: Game State and Turns  ✅ built
Owns the game-state **dictionary** and everything that changes it.

| Function | Status | Job |
|----------|--------|-----|
| `new_game()` | ✅ | Fresh state dictionary |
| `find_legal_move(state, start, end)` | ✅ | Looks up the legal move dictionary from start to end (the window keeps only target squares), or `None` |
| `update_castling_rights(state, move)` | ✅ | Clears rights when king/rook moves or a rook is captured |
| `update_en_passant(state, move)` | ✅ | Sets the en passant square after a double push |
| `make_move(state, move, promotion)` | ✅ | Plays the move, records captures, switches turn (returns nothing) |

### `interface.py`: Click and Button Logic  ✅ built
Decides what each click or button means. It never draws or prints:
every function returns a **result dictionary** (`state`, `messages`,
`promotion`, `played`), and `gui.py` shows it.

| Function | Job |
|----------|-----|
| `button_command(state, name)` | Runs a button: `new` or `help` |
| `try_move(state, start, end, promotion)` | Find the legal move → (ask for a promotion piece) → make it |
| `is_movers_piece(state, square)` | Whether a clicked piece belongs to the side to move (only those can be selected) |
| `legal_targets(state, square)` | Where a clicked piece may go (an empty list marks nothing) |
| `status_lines(state)` | "White to move.", check, checkmate (names the winner), stalemate |
| `captured_by(state, colour)` | Pieces each side has taken |
| `safe_game_status`, `not_built_message` | Let the UI run while engine functions are still outlines |

### `gui.py`: The pygame Window  ✅ built
The **only** module that imports pygame, draws, or reads the mouse and
keyboard (only Esc is used). It turns events into calls to `interface.py` and draws the
result.

| Function | Job |
|----------|-----|
| `run()` | Opens the window; main loop: events → draw → repeat |
| `handle_event`, `handle_click`, `handle_key` | Mouse clicks, buttons, Esc to cancel |
| `press_button(ui, name)` | Runs a button through `interface.button_command` |
| `click_board(ui, square)` | Selects one of your pieces (legal targets marked); a click on a marked square moves it, any other click cancels silently |
| `choose_promotion(ui, letter)` | Finishes a promotion from the Q/R/B/N picker |
| `draw_board`, `draw_piece` | Squares, labels, selection, legal-move dots, check highlight, pieces |
| `load_piece_images(size)` | Loads piece images from `chessgame/assets/pieces/` (`wK.png` ... `bP.png`); a missing image falls back to the Unicode symbol |
| `draw_panel` | Turn, status, captured pieces, buttons, messages |
| `draw_promotion` | The promotion picker over the board |
| `safely`, `quietly` | Show "Not built yet" for unbuilt engine code instead of crashing |

**How players use the window:**
```
click a piece, then its target   move (a picker appears for promotion)
New / Help                       buttons on the right
Esc                              cancel a selection or the picker
close the window                 quit
```

---

## Suggested Build Order

1. `board.py` helpers → 2. `moves.py` (interim demo target: all piece
   movement) → 3. `rules.py` → 4. `game.py`.

There are no automated tests: after each step, check the new
behaviour by hand (see `REQUIREMENTS.md` Section 8). Clicking a piece
shows its legal moves once `rules.get_legal_moves` is written, and
the game is playable once `game.py` is done.
