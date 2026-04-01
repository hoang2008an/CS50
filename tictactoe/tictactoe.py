"""
Tic Tac Toe Player
"""

import math
import copy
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
    return X if len([x for y in board for x in y if x is not EMPTY])%2==0 else O


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    return {(i,j) for i in range(3) for j in range(3) if board[i][j] is EMPTY}


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    if(action[0]<0 or action[0]>2 or action[1]<0 or action[1]>2 or board[action[0]][action[1]] is not EMPTY) :
        raise Exception
    cur=player(board)
    cop=copy.deepcopy(board)
    cop[action[0]][action[1]]=cur
    return cop



def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    for i in range(3):
        if(board[0][i]==board[1][i]and board[0][i]==board[2][i]and board[0][i] is not EMPTY):
            return board[0][i]
    for i in range(3):
        if(board[i][0]==board[i][1]and board[i][0]==board[i][2]and board[i][0] is not EMPTY):
            return board[i][0]
    if(board[0][0]is not EMPTY and board[0][0]==board[1][1]and board[0][0]==board[2][2]):
        return board[0][0]
    
    if(board[0][2]is not EMPTY and board[0][2]==board[1][1]and board[0][2]==board[2][0]):
        return board[0][2]
    return None



def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if(winner(board)is not None):
        return True
    if(len([x for y in board for x in y if x is EMPTY])==0):
        return True
    return False



def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    if(winner(board) ==None):
        return 0
    return 1 if winner(board=board)==X else -1



def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    return dfs(board)[1]
def dfs(board):
    if(terminal(board)):
        return (-abs(utility(board)),None)
    cur_score=-2
    best_move=None
    for act in actions(board):
        new_score=-dfs(result(board,act))[0]
        if new_score>cur_score:
            cur_score=new_score
            best_move=act
    return (cur_score,best_move)

