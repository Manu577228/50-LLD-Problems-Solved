
class TicTacToe:
    WIN_LINES = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    )

    def __init__(self):
        self.board = [" "] * 9
        self.current_player = "X"

    def display_board(self):
        print("\n")
        for i in range(0, 9, 3):
            print(" " + " | ".join(self.board[i:i + 3]))
            if i < 6:
                print("---+---+---")
        print()

    def make_move(self, row, col):
        if not (0 <= row < 3 and 0 <= col < 3):
            return False, "Invalid position! Enter numbers between 1 and 3."

        index = row * 3 + col

        if self.board[index] != " ":
            return False, "Cell already occupied! Try another position."

        self.board[index] = self.current_player
        return True, "Move accepted."

    def switch_player(self):
        self.current_player = "O" if self.current_player == "X" else "X"

    def check_win(self):
        for line in self.WIN_LINES:
            if all(self.board[i] == self.current_player for i in line):
                return True
        return False

    def check_draw(self):
        return " " not in self.board

    def read_move(self):
        while True:
            try:
                text = input(
                    f"Player {self.current_player}, enter row and column (1-3): "
                )

                parts = text.split()

                if len(parts) != 2:
                    print("Enter exactly two numbers, e.g. 2 3.")
                    continue

                row = int(parts[0]) - 1
                col = int(parts[1]) - 1

                success, message = self.make_move(row, col)

                if success:
                    return

                print(message)

            except ValueError:
                print("Invalid input! Please enter numeric values.")
    
    def play(self):
        print("===== TIC TAC TOE =====")
        print("Player 1: X")
        print("Player 2: O")

        self.display_board()

        while True:
            self.read_move()
            self.display_board()

            if self.check_win():
                print(f"Congratulations! Player {self.current_player} wins!")
                break

            if self.check_draw():
                print("Game Over! Match Draw.")
                break

            self.switch_player()


if __name__ == "__main__":
    try:
        game = TicTacToe()
        game.play()

    except (KeyboardInterrupt, EOFError):
        print("\nGame cancelled.")
