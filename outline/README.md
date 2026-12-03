# Unsolved Outline: Two-Player Chess

This folder is a copy of the chess game with the **rules engine left
blank**: every function you need to write has its docstring and a
step-by-step **Plan**, followed by

```python
raise NotImplementedError("module.function_name")
```

Replace that line with your code. Function names and arguments match the
finished game exactly, so the window works as soon as the functions are
filled in.

## Running it

```
cd outline
pip install -r requirements.txt
python main.py
```

The window opens and shows the starting board even before anything is
written. Clicking a piece whose code is missing shows
"Not built yet (needs ...)" in the Messages box, naming the function to
write next. It does not crash.

## What is already done

| File | State |
|------|-------|
| `main.py` | Done: opens the window |
| `chessgame/constants.py` | Done: all constants and lookup dictionaries |
| `chessgame/interface.py` | Done: what each click/button means |
| `chessgame/gui.py` | Done: the pygame window |
| `chessgame/board.py` | `create_board` done |
| `chessgame/game.py` | `new_game` done |

## What to fill in (29 functions)

Work through them in this order: each file only uses the ones above it.

1. **`chessgame/board.py`** (5): `copy_board`, `on_board`,
   `piece_colour`, `piece_type`, `find_king`
2. **`chessgame/moves.py`** (8): `create_move`, `ray_moves`
   (**recursive**), `step_moves`, `pawn_attack_squares`,
   `get_attacked_squares`, `get_pawn_moves`, `get_piece_moves`,
   `apply_move`
3. **`chessgame/rules.py`** (12): `opponent`, `is_square_attacked`,
   `is_in_check`, `can_castle_side`, `get_castling_moves`,
   `get_candidate_moves`, `get_legal_moves`, `get_all_legal_moves`,
   `has_legal_moves`, `is_checkmate`, `is_stalemate`, `get_game_status`
4. **`chessgame/game.py`** (4): `find_legal_move`,
   `update_castling_rights`, `update_en_passant`, `make_move`

Milestones you can see in the window:

- After steps 1–3, clicking a piece marks its legal moves.
- After step 4, moves can be played and the game is fully playable.

## Data formats used everywhere

- **Board:** 8x8 list of lists of one-letter strings. Upper case is
  White (`K Q R B N P`), lower case is Black, `.` is empty.
  Squares are `(row, col)`: row 0 is rank 8, col 0 is file a, so
  `e2 = (6, 4)`.
- **Move:** `{"from": (6, 4), "to": (4, 4), "piece": "P",
  "captured": ".", "special": "double_push"}`. `special` is `None`,
  `"double_push"`, `"en_passant"`, `"promotion"` or `"castle"`.
- **Game state:** `{"board": [...], "turn": "w",
  "castling": {"K": True, "Q": True, "k": True, "q": True},
  "en_passant": None, "captured": []}`

## Checking your work

Play each rule in the window (castling both sides, en passant,
promotion, check, checkmate, stalemate). For a quick check in a Python
shell from this folder:

```python
from chessgame.game import new_game
from chessgame.rules import get_legal_moves
state = new_game()
moves = get_legal_moves(state, 6, 4)          # the e2 pawn
print([m["to"] for m in moves])
```

The e2 pawn should be able to reach `(5, 4)` (e3) and `(4, 4)` (e4).
