"""
Tic Tac Toe Player
"""
import copy


class ActionInvalid(Exception):
    def __init__(self,message="The action is invalid,This move is already taken."):
        self.message = message
        super().__init__(self.message)



X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    x_count = sum(cell == X for row in board for cell in row)
    o_count = sum(cell == O for row in board for cell in row)

    return X if x_count == o_count else O

def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    possible_actions = set()
    for i in range(3):
        for j in range(3):
            if board[i][j] is None:
                possible_actions.add((i, j))

    return possible_actions

def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """

    def is_valid_move(board, action):
        return board[action[0]][action[1]] is None

    try:
        if not is_valid_move(board, action):
            raise ActionInvalid()
        else:
            new_board = copy.deepcopy(board)
            new_board[action[0]][action[1]] = player(board)
            return new_board

    except ActionInvalid as e:
        print(e)
        return None


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    def check_rows(board):
        for i in range(3):
            if board[i][0] == board[i][1] == board[i][2] == X:
                return 1
            if board[i][0] == board[i][1] == board[i][2] == O:
                return -1
        return None

    def check_col(board):
        for i in range(3):
            if board[0][i] == board[1][i] == board[2][i] == X:
                return 1
            if board[0][i] == board[1][i] == board[2][i] == O:
                return -1
        return None

    def check_diag(board):
        if  board[0][0] == board[1][1] == board[2][2] == X or board[2][0] == board[1][1] == board[0][2] == X:
            return 1
        if board[0][0] == board[1][1] == board[2][2] == O or (board[2][0] == board[1][1] == board[0][2] == O):
            return -1
        return None

    if check_rows(board) is not None :
        return check_rows(board)

    elif check_col(board) is not None :
        return check_col(board)

    elif check_diag(board) is not None :
        return check_diag(board)

    else:
        return 0

def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if winner(board) == 1 or winner(board) == -1 :
        return True

    if winner(board) == 0 :
        for row in board:
            for cell in row:
                if cell == EMPTY:
                    return False
        return True

    else:
        return False

def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    if terminal(board) and (winner(board) == 1):
        return 1
    elif terminal(board) and (winner(board) == -1):
        return -1
    else:
        return 0

def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    if terminal(board):
        return None

    current_player = player(board)

    if current_player == X:
        best_score = float("-inf")
        best_move = None
        for action in actions(board):
            score = min_value(result(board, action))
            if score > best_score:
                best_score = score
                best_move = action
        return best_move
    else:
        best_score = float("inf")
        best_move = None
        for action in actions(board):
            score = max_value(result(board, action))
            if score < best_score:
                best_score = score
                best_move = action
        return best_move


def max_value(board):
    if terminal(board):
        return utility(board)
    v = float("-inf")
    for action in actions(board):
        v = max(v, min_value(result(board, action)))
    return v


def min_value(board):
    if terminal(board):
        return utility(board)
    v = float("inf")
    for action in actions(board):
        v = min(v, max_value(result(board, action)))
    return v