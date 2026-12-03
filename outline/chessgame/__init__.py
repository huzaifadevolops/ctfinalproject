"""Two-player chess game in a pygame window.

Modules:
    constants  - shared constants and lookup dictionaries
    board      - creating, copying and inspecting the board
    moves      - move generation for each piece (no check filtering)
    rules      - attack detection, check, legal moves, game-end detection
    game       - game state, finding and making moves
    interface  - what each click or button means (returns messages)
    gui        - the pygame window: drawing and the mouse
"""
