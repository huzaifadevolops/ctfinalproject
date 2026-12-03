# Project Requirements: Two-Player Terminal Chess

**Language:** Python 3, standard library plus pygame-ce for the window
**Platform:** Desktop window (pygame). The original proposal used the
terminal; the interface was changed to pygame on 2026-11-06 (Prompt 8 in
`PROMPTS.md`). On 2026-11-09 the typed command box was removed: moves
and actions are made only with the mouse (Prompt 17). Undo and the
on-screen move list were removed the same day (Prompt 21), and so
were saving and loading (Prompt 22). The automated tests were removed
(Prompt 24); testing is now done by hand (Section 8).
**Source:** Derived from the project proposal (in `CLAUDE.md`)

---

## 1. Purpose and Scope

A two-player chess game that runs in a pygame window. Two people share one
computer and take turns making moves by clicking a piece and then its
target square; buttons start a new game and show help. The
program redraws the board after every move, rejects illegal moves, and
announces check, checkmate and stalemate.

The core of the project is the **rules engine**: working out which moves are
legal in a given position, including excluding moves that would leave the
moving player's own king in check.

**Out of scope:** AI/computer opponent, network play, clocks or timers, draw by repetition / 50-move rule (unless added later).

---

## 2. Requirement Priorities

| Priority | Meaning |
|----------|---------|
| **Must** | Required for the final demo |
| **Should** | Planned for the final demo |
| **Could** | Implemented only if time allows |

---

## 3. Functional Requirements

### 3.1 Board Setup and Display

| ID | Requirement | Priority | Milestone |
|----|-------------|----------|-----------|
| FR-01 | The program shall create the standard chess starting position. | Must | Interim |
| FR-02 | The board shall be drawn in the window with rank (1–8) and file (a–h) labels. | Must | Interim |
| FR-03 | The board shall be redrawn after every successful move. | Must | Interim |
| FR-04 | Pieces shall be drawn using images (the GPL-licensed "cburnett" set in `chessgame/assets/pieces/`) mapped from piece letters, falling back to Unicode chess symbols if an image is missing. | Must | Interim |
| FR-05 | The program shall show whose turn it is before each move. | Must | Interim |

### 3.2 Input and Turn Handling

| ID | Requirement | Priority | Milestone |
|----|-------------|----------|-----------|
| FR-06 | The program shall accept moves made by clicking the from square and then the to square. | Must | Interim |
| FR-07 | *(Removed 2026-11-09, Prompt 38: moves and squares are not written out as text; `notation.py` was removed.)* | – | – |
| FR-08 | Players shall alternate turns, starting with White. | Must | Interim |
| FR-09 | A player shall only be allowed to move their own pieces. | Must | Interim |

### 3.3 Piece Movement

| ID | Requirement | Priority | Milestone |
|----|-------------|----------|-----------|
| FR-10 | Pawns shall move one square forward, two squares from their starting rank, and capture diagonally. | Must | Interim |
| FR-11 | Knights shall move in an L-shape and may jump over pieces. | Must | Interim |
| FR-12 | Bishops shall move any distance diagonally. | Must | Interim |
| FR-13 | Rooks shall move any distance horizontally or vertically. | Must | Interim |
| FR-14 | Queens shall move any distance diagonally, horizontally or vertically. | Must | Interim |
| FR-15 | Kings shall move one square in any direction. | Must | Interim |
| FR-16 | Sliding pieces (rook, bishop, queen) shall stop at the board edge or at the first piece in their path, capturing it only if it belongs to the opponent. | Must | Interim |
| FR-17 | No piece shall move off the board or capture a piece of its own colour. | Must | Interim |

### 3.4 Special Moves

| ID | Requirement | Priority | Milestone |
|----|-------------|----------|-----------|
| FR-18 | **Castling** (king-side and queen-side) shall be allowed only when the king and chosen rook have not moved, the squares between them are empty, and the king is not in check, does not pass through an attacked square, and does not land on one. | Must | Final |
| FR-19 | **En passant** shall be allowed only on the move immediately after an opposing pawn advances two squares past the capturing pawn. | Must | Final |
| FR-20 | **Pawn promotion** shall occur when a pawn reaches the last rank; the player shall choose a queen, rook, bishop or knight. | Must | Final |

### 3.5 Legal-Move Validation and Game State

| ID | Requirement | Priority | Milestone |
|----|-------------|----------|-----------|
| FR-21 | A move that would leave the moving player's own king in check shall not be allowed. | Must | Final |
| FR-22 | The program shall detect and announce when a player is in **check**. | Must | Final |
| FR-23 | The program shall detect and announce **checkmate** and end the game, naming the winner. | Must | Final |
| FR-24 | The program shall detect and announce **stalemate** and end the game as a draw. | Must | Final |
| FR-25 | Game state shall track the side to move, castling rights and the en passant target square. | Must | Final |

### 3.6 Commands and Extra Features

| ID | Requirement | Priority | Milestone |
|----|-------------|----------|-----------|
| FR-26 | Clicking a piece shall mark all of its legal moves on the board. | Should | Final |
| FR-27 | *(Removed 2026-11-09, Prompts 21 and 22: the moves played are not listed or kept.)* | – | – |
| FR-28 | *(Removed 2026-11-09, Prompt 21: there is no undo.)* | – | – |
| FR-29 | The program shall keep a list of captured pieces. | Should | Final |
| FR-30 | *(Removed 2026-11-09, Prompt 22: there is no saving or loading.)* | – | – |
| FR-31 | *(Removed 2026-11-09, Prompt 22: there is no saving or loading.)* | – | – |
| FR-32 | A Help button shall explain how to play. | Should | Final |
| FR-33 | Closing the window shall exit the game cleanly. | Must | Interim |

---

## 4. Error Handling Requirements

The program must never crash on bad input. Since 2026-11-09 (Prompt 19)
illegal moves are **prevented** rather than rejected afterwards: a player
can only select their own pieces, and a piece only moves to one of the
squares marked as legal (from `rules.get_legal_moves`). Any other click
just cancels the selection, so cases EH-02 to EH-06 cannot happen.
Since Prompt 38 no message is shown for these cases either: as on
chess.com, a click that is not a legal move simply does nothing.

| ID | Invalid input / situation | Expected behaviour |
|----|---------------------------|--------------------|
| EH-01 | *(Removed 2026-11-09: moves are no longer typed, so there is no malformed text input.)* | – |
| EH-02 | Starting square is empty | Nothing is selected |
| EH-03 | Attempt to move the opponent's piece | The piece cannot be selected; nothing happens |
| EH-04 | Attempt to capture one's own piece | Not a marked square; clicking another own piece selects it instead |
| EH-05 | Move not allowed for that piece type, or blocked by another piece | Not a marked square; the selection is cancelled |
| EH-06 | Move that leaves or puts own king in check | Not a marked square; a piece with no legal moves is selected but no squares are marked |
| EH-07 | Invalid promotion choice | Only queen, rook, bishop and knight are offered |
| EH-08 | *(Removed 2026-11-09, Prompt 21: there is no undo.)* | – |
| EH-09 | *(Removed 2026-11-09, Prompt 22: there is no saving or loading.)* | – |

---

## 5. Technical Requirements (Required Python Features)

| ID | Feature | Required usage |
|----|---------|----------------|
| TR-01 | **Lists** | Board as an 8×8 list of lists; legal moves, captured pieces and messages stored in lists. |
| TR-02 | **Dictionaries** | Movement directions per piece type; piece letter → display symbol and piece letter → image file maps; game-state dictionary (turn, castling rights, en passant square). |
| TR-03 | **Strings** | Pieces stored as letters (`"P"`, `"n"`) and inspected with string methods (`isupper`, `upper`); file and rank labels from `FILES`/`RANKS`; building the status messages. |
| TR-04 | **Nested iteration** | Nested loops over rows and columns to locate pieces, generate all moves for a side, and check whether a king is attacked. |
| TR-05 | **Recursion** | `ray_moves` generates rook, bishop and queen moves recursively, one square at a time, until it hits the board edge or a piece. |

---

## 6. Program Structure

The code shall be split into short, reusable functions. Planned functions:

| Function | Responsibility |
|----------|----------------|
| `create_board()` | Return the starting 8×8 board. |
| `draw_board(...)` (gui.py) | Draw the board with labels in the window. |
| `get_piece_moves(board, row, col, state)` | Pseudo-legal moves for one piece. |
| `ray_moves(board, row, col, d_row, d_col, colour)` | **Recursive** sliding-piece move generation. |
| `is_in_check(board, colour)` | Whether the given side's king is attacked. |
| `get_legal_moves(board, row, col, state)` | Pseudo-legal moves filtered to exclude self-check. |
| `make_move(board, move, state)` | Apply a move, including special moves, and update state. |
| `is_checkmate(board, colour, state)` | In check with no legal moves. |
| `main()` / `gui.run()` | Game loop: draw, read clicks, validate, switch turns. |

Additional helper functions (e.g. `is_stalemate`, `find_legal_move`)
may be added as development progresses.

---

## 7. Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-01 | Uses only the Python standard library, plus pygame-ce for the window (`pip install -r requirements.txt`). |
| NFR-02 | Modular design using small, single-purpose functions. |
| NFR-03 | Meaningful variable and function names. |
| NFR-04 | Consistent indentation and formatting. |
| NFR-05 | Appropriate comments and docstrings. |
| NFR-06 | Lines kept within 80 characters wherever possible. |
| NFR-07 | Program never crashes on user input (see Section 4). |

---

## 8. Testing Requirements

There is no automated test suite (removed 2026-11-09, Prompt 24). Each
area below is checked **by hand**: set up the situation by playing
moves in the window and confirm that the marked squares, messages and
board are correct.

| ID | Area to check by hand |
|----|-----------|
| TS-01 | Valid and invalid moves for every piece type. |
| TS-02 | Moves through other pieces and off the board are not legal moves. |
| TS-03 | Moves that expose the player's own king to check are not legal moves (including pinned pieces). |
| TS-04 | Castling: allowed and disallowed cases (moved king/rook, blocked path, through/into/out of check). |
| TS-05 | En passant: valid immediately after a double pawn push, invalid one move later. |
| TS-06 | Pawn promotion to each allowed piece. |
| TS-07 | Check, checkmate (e.g. Fool's Mate) and stalemate detection. |
| TS-08 | Incorrect user inputs and unusual game situations (Section 4). |
| TS-09 | *(Removed 2026-11-09, Prompt 21: there is no undo.)* |
| TS-10 | *(Removed 2026-11-09, Prompt 22: there is no saving or loading.)* |

---

## 9. Milestones

### Interim Demo (~50% complete)
- [ ] Board setup and display (FR-01 – FR-05)
- [ ] Click input (FR-06)
- [ ] Basic movement for all six piece types (FR-10 – FR-15)
- [ ] Turn handling and player validation (FR-08, FR-09)
- [ ] Board boundary and obstruction checks (FR-16, FR-17)
- [ ] Demo existing functionality, explain the code, list remaining work

### Final Demo
- [ ] Full legal-move validation (FR-21)
- [ ] Check, checkmate and stalemate detection (FR-22 – FR-24)
- [ ] Castling, en passant and promotion (FR-18 – FR-20)
- [ ] Show legal moves for a square (FR-26)
- [ ] Input error handling and edge-case checks by hand (Section 4, Section 8)

---

## 10. Team Responsibilities

All team members collaborate on testing, debugging, reviewing one another's
code and integrating individual components into the final program.
