# “Design a console-based TicTacToe game for two players.
# The system should validate moves, update a 3×3 board, detect wins or draws, and 
# display the game state after every turn.
# Implement the full game loop in a single Python file without external dependencies.”

class TicTacToe:
    WIN_LINES = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
        (0, 4, 8), (2, 4, 6),              # diagonals
    )

    def __init__(self):
        self.board = [" "] * 9
        self.current_player = "X"

    def display_board(self):
        rows = (" | ".join(self.board[i:i + 3]) for i in range(0, 9, 3))
        print("\n " + "\n---+---+---\n ".join(rows) + "\n")

    def make_move(self, row, col):
        if not (0 <= row < 3 and 0 <= col < 3):
            return False, "Invalid position. Use numbers 1 to 3."
        index = row * 3 + col
        if self.board[index] != " ":
            return False, "Cell already taken."
        self.board[index] = self.current_player
        return True, "Move accepted."

    def switch_player(self):
        self.current_player = "O" if self.current_player == "X" else "X"

    def check_win(self):
        return any(
            all(self.board[i] == self.current_player for i in line)
            for line in self.WIN_LINES
        )

    def check_draw(self):
        # Call only after check_win()
        return " " not in self.board

    def read_move(self):
        while True:
            text = input(f"Player {self.current_player}, enter row and column (1-3): ")
            try:
                row, col = (int(part) - 1 for part in text.split())
            except ValueError:
                print("Please enter two numbers, for example: 2 3")
                continue
            success, message = self.make_move(row, col)
            if success:
                return
            print(message)

    def play(self):
        self.display_board()
        while True:
            self.read_move()
            self.display_board()
            if self.check_win():
                print(f"Player {self.current_player} wins!")
                return
            if self.check_draw():
                print("Game is a draw!")
                return
            self.switch_player()


if __name__ == "__main__":
    try:
        TicTacToe().play()
    except (KeyboardInterrupt, EOFError):
        print("\nGame cancelled.")
