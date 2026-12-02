from ion import *
from kandinsky import *
from time import *
from random import *
from math import *

LIGHT_BROWN = (196, 164, 132)
DARK_BROWN = (92, 64, 51)
# is it hacky to also use these 2 as identifiers for board/piece color? probably, but it works
WHITE = (255,255,255)
BLACK = (0,0,0)

GRAY = (60,60,60)
RED = (255,0,0)
GREEN = (0,128,0)

# this is for the GUI
SELECT = 0
PLACE = 1

# this is for the del button on the calculator
# I couldn't find the const value from ion for it, but I could find the number, so this is what I did
KEY_BACK = 17


def print_board(board):
    for row in board:
        for piece in row:
            if piece == None:
                print("__ ", end="")
            else:
                print(piece + " ", end="")
        print()
    print()


"""
Move validation

There are two layers to this:
  1: functions that give us every possible move for different pieces ignoring checks or checkmates

  2: functions that only give us legal moves.
"""


def piece_color(piece):
    if piece == None:
        return None
    if piece[0] == "w":
        return WHITE
    return BLACK


def move_color(move):
    if move[0] == "w":
        return WHITE
    return BLACK


def pos_on_board(row, col):
    if row < 0 or row > 7 or col < 0 or col > 7:
        return False
    return True


def get_pawn_moves(board, pos, move_history):
    player = piece_color(board[pos[0]][pos[1]])
    end_positions = []
    if(piece_color(board[pos[0]][pos[1]]) == WHITE):
        if board[pos[0] - 1][pos[1]] == None:
            end_positions.append([pos[0] - 1, pos[1]])
        if pos[0] == 6 and board[pos[0] - 2][pos[1]] == None and board[pos[0] - 1][pos[1]] == None:
            end_positions.append([pos[0] - 2, pos[1]])
        if pos[1] > 0 and piece_color(board[pos[0] - 1][pos[1] - 1]) == BLACK:
            end_positions.append([pos[0] - 1, pos[1] - 1])
        if pos[1] < 7 and piece_color(board[pos[0] - 1][pos[1] + 1]) == BLACK:
            end_positions.append([pos[0] - 1, pos[1] + 1])
    else:
        if board[pos[0] + 1][pos[1]] == None:
            end_positions.append([pos[0] + 1, pos[1]])
        if pos[0] == 1 and board[pos[0] + 2][pos[1]] == None and board[pos[0] + 1][pos[1]] == None:
            end_positions.append([pos[0] + 2, pos[1]])
        if pos[1] > 0 and piece_color(board[pos[0] + 1][pos[1] - 1]) == WHITE:
            end_positions.append([pos[0] + 1, pos[1] - 1])
        if pos[1] < 7 and piece_color(board[pos[0] + 1][pos[1] + 1]) == WHITE:
            end_positions.append([pos[0] + 1, pos[1] + 1])
    
    # en passant
    if len(move_history) == 0:
        return end_positions
    prev_move = move_history[len(move_history) - 1]
    if prev_move[1] == "p":
        if player == WHITE and prev_move[2] == "1" and prev_move[4] == "3":
            pawn_col = int(prev_move[3])
            if pos[0] == 3 and (pos[1] == pawn_col + 1 or pos[1] == pawn_col - 1):
                end_positions.append([2, pawn_col])
        if player == BLACK and prev_move[2] == "6" and prev_move[4] == "4":
            pawn_col = int(prev_move[3])
            if pos[0] == 4 and (pos[1] == pawn_col + 1 or pos[1] == pawn_col - 1):
                end_positions.append([5, pawn_col])
    return end_positions


def get_knight_moves(board, pos, move_history):
    possible_end_positions = [
        [pos[0] + 2, pos[1] + 1],
        [pos[0] + 2, pos[1] - 1],
        [pos[0] + 1, pos[1] + 2],
        [pos[0] + 1, pos[1] - 2],
        [pos[0] - 1, pos[1] + 2],
        [pos[0] - 1, pos[1] - 2],
        [pos[0] - 2, pos[1] + 1],
        [pos[0] - 2, pos[1] - 1]
    ]
    end_positions = []
    for end_pos in possible_end_positions:
        if pos_on_board(end_pos[0], end_pos[1]) \
        and piece_color(board[pos[0]][pos[1]]) != piece_color(board[end_pos[0]][end_pos[1]]):
            end_positions.append(end_pos)
    return end_positions


def get_king_moves(board, pos, move_history):
    possible_end_positions = [
        [pos[0] + 1, pos[1] - 1],
        [pos[0] + 1, pos[1]],
        [pos[0] + 1, pos[1] + 1],
        [pos[0], pos[1] - 1],
        [pos[0], pos[1] + 1],
        [pos[0] - 1, pos[1] - 1],
        [pos[0] - 1, pos[1]],
        [pos[0] - 1, pos[1] + 1]
    ]
    end_positions = []
    for end_pos in possible_end_positions:
        if pos_on_board(end_pos[0], end_pos[1]) \
        and piece_color(board[pos[0]][pos[1]]) != piece_color(board[end_pos[0]][end_pos[1]]):
            end_positions.append(end_pos)
    return end_positions


def get_rook_moves(board, pos, move_history):
    end_positions = []
    current_index = 0
    for direction in [[1,0], [-1,0], [0,1], [0,-1]]:
        current_pos = [pos[0], pos[1]]
        while(1):
            current_pos[0] += direction[0]
            current_pos[1] += direction[1]
            if not pos_on_board(current_pos[0], current_pos[1]):
                break
            elif board[current_pos[0]][current_pos[1]] == None:
                end_positions.append([current_pos[0], current_pos[1]])
            elif piece_color(board[current_pos[0]][current_pos[1]]) == piece_color(board[pos[0]][pos[1]]):
                break
            else:
                end_positions.append([current_pos[0], current_pos[1]])
                break
    
    return end_positions


def get_bishop_moves(board, pos, move_history):
    end_positions = []
    current_index = 0
    for direction in [[1,1], [1,-1], [-1,1], [-1,-1]]:
        current_pos = [pos[0], pos[1]]
        while(1):
            current_pos[0] += direction[0]
            current_pos[1] += direction[1]
            if not pos_on_board(current_pos[0], current_pos[1]):
                break
            elif board[current_pos[0]][current_pos[1]] == None:
                end_positions.append([current_pos[0], current_pos[1]])
            elif piece_color(board[current_pos[0]][current_pos[1]]) == piece_color(board[pos[0]][pos[1]]):
                break
            else:
                end_positions.append([current_pos[0], current_pos[1]])
                break
    
    return end_positions


def get_queen_moves(board, pos, move_history):
    end_positions = get_bishop_moves(board, pos, move_history)
    end_positions.extend(get_rook_moves(board, pos, move_history))
    return end_positions


def get_moves(board, pos, move_history):
    if board[pos[0]][pos[1]][1] == "p":
        return get_pawn_moves(board, pos, move_history)
    if board[pos[0]][pos[1]][1] == "r":
        return get_rook_moves(board, pos, move_history)
    if board[pos[0]][pos[1]][1] == "n":
        return get_knight_moves(board, pos, move_history)
    if board[pos[0]][pos[1]][1] == "b":
        return get_bishop_moves(board, pos, move_history)
    if board[pos[0]][pos[1]][1] == "q":
        return get_queen_moves(board, pos, move_history)
    if board[pos[0]][pos[1]][1] == "k":
        return get_king_moves(board, pos, move_history)


def in_check(board, player, move_history):
    king_pos = []
    for row in range(8):
        for col in range(8):
            if (player == WHITE and board[row][col] == "wk") or (player == BLACK and board[row][col] == "bk"):
                king_pos = [row, col]
    
    for row in range(8):
        for col in range(8):
            color = piece_color(board[row][col])
            if color != player and color != None:
                if king_pos in get_moves(board, [row, col], move_history):
                    return True
    return False


# Make a move, assuming it is a move that the piece could physically make (not neccessarily legally)
# Note: does not deal with promotions
def make_move(board, start_pos, end_pos):
    player = piece_color(board[start_pos[0]][start_pos[1]])
    # special case: with en passant, we have to manually remove the pawn
    # if the piece moved is a pawn, and the pawn column changed, but the landing spot is empty,
    # the only way that move could have been validated is if it was en passant
    if board[start_pos[0]][start_pos[1]][1] == "p" and end_pos[1] != start_pos[1]:
        if board[end_pos[0]][end_pos[1]] is None:
            if player == WHITE:
                board[end_pos[0] + 1][end_pos[1]] = None
            else:
                board[end_pos[0] - 1][end_pos[1]] = None

    # move the piece
    board[end_pos[0]][end_pos[1]] = board[start_pos[0]][start_pos[1]]
    board[start_pos[0]][start_pos[1]] = None

    # special case: with castling, we also have to move the rook
    # if the king moved 2 spaces, the only way that move could have been validated is
    # if it is was castling
    if board[end_pos[0]][end_pos[1]][1] == "k":
        row = end_pos[0]
        if start_pos[1] == 4 and end_pos[1] == 6:
            board[row][5] = board[row][7]
            board[row][7] = None
        elif start_pos[1] == 4 and end_pos[1] == 2:
            board[row][3] = board[row][0]
            board[row][0] = None      


def has_legal_moves(board, player, move_history):
    for row in range(8):
        for col in range(8):
            if piece_color(board[row][col]) == player:
                candidate_moves = get_moves(board, [row,col], move_history)
                for move in candidate_moves:
                    board_copy = [[None for _ in range(8)] for __ in range(8)]
                    for copy_row in range(8):
                        for copy_col in range(8):
                            board_copy[copy_row][copy_col] = board[copy_row][copy_col]
                    make_move(board_copy, [row, col], move)

                    if not in_check(board_copy, player, move_history):
                        return True
    return False


def validate_castle(board, direction, player, move_history):
    """
    Rules for castling:
        1: All the spaces between the king and rook must be empty
        2: The rook and king must have never moved once the entire game
        3: All the squares from the initial king spot to the final king spot must not be threateaned
    """
    row = 7
    if player == BLACK:
        row = 0

    # Rule 1: All the spaces between the king and rook must be empty
    if direction == "left":
        if board[row][3] != None or board[row][2] != None or board [row][1] != None :
            return False
    elif direction == "right":
        if board[row][5] != None or board[row][6] != None:
            return False

    # Rule 2: The rook and king must have never moved once the entire game
    for move in move_history:
        if move_color(move) == player and move[1] == "k":
            return False
        if move_color(move) == player and move[1] == "r":
            if move[3] == "0" and direction == "left":
                return False
            elif move[3] == "7" and direction == "right":
                return False
    
    board_copy = [[None for _ in range(8)] for __ in range(8)]
    for r in range(8):
        for c in range(8):
            board_copy[r][c] = board[r][c]

    # Rule 3: All the squares from the initial king spot to the final king spot must not be threateaned
    if in_check(board_copy, player, move_history):
        return False

    if direction == "left":
        board_copy[row][3] = board_copy[row][4]
        board_copy[row][4] = None
    elif direction == "right":
        board_copy[row][5] = board_copy[row][4]
        board_copy[row][4] = None
    if in_check(board_copy, player, move_history):
        return False
    
    if direction == "left":
        board_copy[row][2] = board_copy[row][3]
        board_copy[row][3] = None
    elif direction == "right":
        board_copy[row][6] = board_copy[row][5]
        board_copy[row][5] = None
    if in_check(board_copy, player, move_history):
        return False

    return True


def validate_move(board, start_pos, end_pos, move_history):
    player = piece_color(board[start_pos[0]][start_pos[1]])
    piece = board[start_pos[0]][start_pos[1]]

    # special case: castling
    if piece[1] == "k" and start_pos[1] == 4:
        if end_pos[1] == 6:
            return validate_castle(board, "right", player, move_history)
        elif end_pos[1] == 2:
            return validate_castle(board, "left", player, move_history)

    if end_pos not in get_moves(board, start_pos, move_history):
        return False

    # check if the player in check after the move
    board_copy = [[None for _ in range(8)] for __ in range(8)]
    for row in range(8):
        for col in range(8):
            board_copy[row][col] = board[row][col]
    make_move(board_copy, start_pos, end_pos)

    if in_check(board_copy, player, move_history):
        return False
    return True

"""
Below are all the drawing functions.

The draw_piece() functions draws a piece at a specific position on the board
This function takes a while especially if you do it for every piece on the board,
so it should be called as rarely as possible and only for pieces that change.

If this function is called for every piece on the board every time the cursor is moved, the game
will be painfully slow especially at the game when there are 32 pieces.
"""
def draw_piece(row, col, piece, piece_color=WHITE, bg_color=None):
    if bg_color != None:
        fill_rect(3 + col * 27, 3 + row * 27, 27, 27, bg_color)
    elif (row + col) % 2 == 0:
        fill_rect(3 + col * 27, 3 + row * 27, 27, 27, LIGHT_BROWN)
    else:
        fill_rect(3 + col * 27, 3 + row * 27, 27, 27, DARK_BROWN)

    if piece == None:
        return 
    pixels = []
    
    if piece[0] == "b" and piece_color == WHITE:
        piece_color = BLACK
    # I used https://www.piskelapp.com/p/create/sprite to make the sprites. 
    # Then I made a python script to convert the sprites into the format below.
    if piece[1] == "p":
        pixels = ['000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000111000000000000', '000000000001111100000000000', '000000000011111110000000000', '000000000011111110000000000', '000000000011111110000000000', '000000000001111100000000000', '000000000000111000000000000', '000000000001111100000000000', '000000000011111110000000000', '000000000000111000000000000', '000000000000111000000000000', '000000000000111000000000000', '000000000000111000000000000', '000000000000111000000000000', '000000000001111100000000000', '000000000011111111000000000', '000000001111111111100000000', '000000011111111111110000000', '000000011111111111110000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000']
    elif piece[1] == "r":
        pixels = ['000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000111000000000000', '000000111000111000111000000', '000000111000111000111000000', '000000111000111000111000000', '000000111100111001111000000', '000000011111111111110000000', '000000001111111111100000000', '000000000111111111000000000', '000000000111111111000000000', '000000000111111111000000000', '000000000111111111000000000', '000000001111111111100000000', '000000001111111111100000000', '000000001111111111100000000', '000000011111111111110000000', '000000011111111111110000000', '000000011111111111110000000', '000001111111111111111100000', '000001111111111111111100000', '000001111111111111111100000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000']
    elif piece[1] == "n":
        pixels = ['000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000010000000000000', '000000000000110000000000000', '000000000001111110000000000', '000000000011111111100000000', '000000000111111111110000000', '000000000111111111111000000', '000000001111111111111000000', '000000011111101111111100000', '000000011110001111111100000', '000000001100011111111100000', '000000000000111111111100000', '000000000001111111111100000', '000000000011111111111100000', '000000000111111111111000000', '000000000111111111111000000', '000000001111111111111000000', '000000001111111111111000000', '000000001111111111111000000', '000000111111111111111110000', '000000111111111111111110000', '000000111111111111111110000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000']
    elif piece[1] == "b":
        pixels = ['000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000110000000000000', '000000000000110000000000000', '000000000001110010000000000', '000000000011100010000000000', '000000000111000111000000000', '000000000111001111000000000', '000000001111001111100000000', '000000001110001111100000000', '000000011110011111110000000', '000000011110011111110000000', '000000011110011111110000000', '000000011110011111110000000', '000000011111111111110000000', '000000001111111111100000000', '000000001111111111100000000', '000000000111111111000000000', '000000000111111111000000000', '000000000011111110000000000', '000001111111111111111100000', '000001111111111111111100000', '000001111111111111111100000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000']
    elif piece[1] == "q":
        pixels = ['000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000111000000000000', '000000000001111100000000000', '000000000001111100000000000', '000011100001111100001110000', '000111110000111000011111000', '000111110000010000011111000', '000111110000111000011111000', '000011100000111000001110000', '000001110000111000011100000', '000001110000111000011100000', '000000111000111000111000000', '000000111111111111111000000', '000000011111111111110000000', '000000011111111111110000000', '000000011111111111110000000', '000000001111111111100000000', '000000001111111111100000000', '000000001111111111100000000', '000001111111111111111100000', '000001111111111111111100000', '000001111111111111111100000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000']
    elif piece[1] == "k":
        pixels = ['000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000', '000000000000111000000000000', '000000000000111000000000000', '000000000011111110000000000', '000000000011111110000000000', '000000000000111000000000000', '000000000000111000000000000', '000001111100111001111100000', '000011111110111011111110000', '000111111111111111111111000', '000111111111111111111111000', '000111100111111111001111000', '000111100001111100001111000', '000011110000111000011110000', '000001111000111000111100000', '000000111100111001111000000', '000000111111111111111000000', '000000011111111111110000000', '000000011111111111110000000', '000001111111111111111100000', '000001111111111111111100000', '000001111111111111111100000', '000000000000000000000000000', '000000000000000000000000000', '000000000000000000000000000']
    
    for r in range(27):
        for c in range(27):
            if pixels[r][c] == "1":
                # fill_rect(3 + c + col * 27, 3 + r + row * 27, 1, 1, piece_color)
                set_pixel(3 + c + col * 27, 3 + r + row * 27, piece_color)


def draw_cursor(cursor, color=RED):
    fill_rect(3 + cursor[1] * 27, 3 + cursor[0] * 27, 1, 27, color)
    fill_rect(3 + cursor[1] * 27, 3 + cursor[0] * 27, 27, 1, color)
    fill_rect(3 + (cursor[1] + 1) * 27 - 1, 3 + cursor[0] * 27, 1, 27, color)
    fill_rect(3 + cursor[1] * 27, 3 + (cursor[0] + 1) * 27 - 1, 27, 1, color)


def display_game_state(board, player, move_number, move_history):
    fill_rect(219, 0, 101, 222, GRAY)
    if not has_legal_moves(board, player, move_history):
        fill_rect(219, 0, 101, 150, GRAY)
        if not in_check(board, player, move_history):
            # statemate
            draw_string("Draw", 229, 10, WHITE, GRAY)
        elif player == WHITE:
            draw_string("Black", 229, 10, WHITE, GRAY)
            draw_string("Wins", 229, 30, WHITE, GRAY)
        elif player == BLACK:
            draw_string("White", 229, 10, WHITE, GRAY)
            draw_string("Wins", 229, 30, WHITE, GRAY)
        return
    elif in_check(board, player, move_history):
        draw_string("In Check", 229, 80, RED, GRAY)
    draw_string("Turn " + str(move_number), 229, 10, WHITE, GRAY)
    if player == WHITE:
        draw_string("White to", 229, 30, WHITE, GRAY)
    else:
        draw_string("Black to", 229, 30, WHITE, GRAY)
    draw_string("move", 229, 50, WHITE, GRAY)


# this function draws the entire board
# this is slow, use display_board to draw the board and only redraw parts of the board that changed
# however this is required the first time you draw the board
def display_entire_board(board, cursor, gui_mode, sel_piece):
    fill_rect(0,0,320,222, GRAY)
    for row in range(8):
        for col in range(8):
            draw_piece(row, col, board[row][col])
    draw_cursor(cursor)


# optimized draw function: uses the board info for the previous input to only draw as little as possible
def display_board(board, cursor, gui_mode, sel_piece, prev_board, prev_cursor, prev_gui_mode, prev_sel_piece):
    # pieces_drawn = 0
    for row in range(8):
        for col in range(8):
            if board[row][col] != prev_board[row][col] \
            or (not (cursor == prev_cursor) \
                and ((row == cursor[0] and col == cursor[1]) or (row == prev_cursor[0] and col == prev_cursor[1])) ) \
            or ((sel_piece != prev_sel_piece or gui_mode != prev_gui_mode)
                and ((row == sel_piece[0] and col == sel_piece[1]) or (row == prev_sel_piece[0] and col == prev_sel_piece[1])))\
            :
                # pieces_drawn += 1
                if [row, col] == sel_piece and gui_mode == PLACE:
                    draw_piece(row, col, board[row][col], bg_color=GREEN)
                else:
                    draw_piece(row, col, board[row][col])
    # print("Pieces drawn: " + str(pieces_drawn))
    draw_cursor(cursor)


# await any one of the inputs passed into this function
def await_input(*argv):
    while(1):
        for possible_key in argv:
            if keydown(possible_key):
                key = possible_key
                while keydown(key):
                    pass
                return key


# When a player promotes, put a menu off to the side that allows the user to choose a piece to promote to.
def promote_piece(board, pos):
    player = WHITE
    GUI_COLOR = GRAY
    CURSOR_COLOR = RED
    if pos[0] == 7:
        player = BLACK

    # 0, 1, 2, 3
    # 0 is queen, 1 is knight, 2 is rook, 3 bishop
    cursor = 0
    while(1):
        if player == WHITE:
            draw_piece(4, 9, "wq", bg_color=GUI_COLOR)
            draw_piece(5, 9, "wn", bg_color=GUI_COLOR)
            draw_piece(6, 9, "wr", bg_color=GUI_COLOR)
            draw_piece(7, 9, "wb", bg_color=GUI_COLOR)
        else:
            draw_piece(4, 9, "bq", bg_color=GUI_COLOR)
            draw_piece(5, 9, "bn", bg_color=GUI_COLOR)
            draw_piece(6, 9, "br", bg_color=GUI_COLOR)
            draw_piece(7, 9, "bb", bg_color=GUI_COLOR)
        draw_cursor([cursor + 4, 9], color=CURSOR_COLOR)
        key = await_input(KEY_DOWN, KEY_UP, KEY_EXE, KEY_OK)
        if key == KEY_DOWN and cursor < 3:
            cursor += 1
        elif key == KEY_UP and cursor > 0:
            cursor -= 1
        elif key == KEY_EXE or key == KEY_OK:
            if player == WHITE:
                board[pos[0]][pos[1]] = "w"
            elif player == BLACK:
                board[pos[0]][pos[1]] = "b"
            if cursor == 0:
                board[pos[0]][pos[1]] += "q"
            elif cursor == 1:
                board[pos[0]][pos[1]] += "n"
            elif cursor == 2:
                board[pos[0]][pos[1]] += "r"
            elif cursor == 3:
                board[pos[0]][pos[1]] += "b"
            fill_rect(219, 0, 101, 222, GRAY)
            return


def reset_board(board):
    for row in range(8):
        for col in range(8):
            board[row][col] = None
    
    for col in range(8):
        board[6][col] = "wp"
        board[1][col] = "bp"
        
    board[0][0] = "br"
    board[0][1] = "bn"
    board[0][2] = "bb"
    board[0][3] = "bq"
    board[0][4] = "bk"
    board[0][5] = "bb"
    board[0][6] = "bn"
    board[0][7] = "br"
    board[7][0] = "wr"
    board[7][1] = "wn"
    board[7][2] = "wb"
    board[7][3] = "wq"
    board[7][4] = "wk"
    board[7][5] = "wb"
    board[7][6] = "wn"
    board[7][7] = "wr"


def main():
    # here is the notation I am using: 
    # [w/b, color of the piece][r/n/b/q/k, what type of piece it is]
    # or, if there is no piece, just put None
    board = [[None, None, None, None, None, None, None, None] for i in range(8)]
    player = WHITE
    move_number = 1
    # positions are arrays of 2 items. They use the format [row, col]. For example, [0,0] would be A8, [6,4] would be E2 

    # The move_history is an array of 6 character strings
    # uses the format [what piece it is, example bp or wr or whatever][position initial, example 11][position final, example 21]
    # This will be used to figure out if we can castle or en passant
    move_history = []

    gui_mode = SELECT
    cursor = [6,4]
    sel_piece = [0,0]

    prev_board = [[None, None, None, None, None, None, None, None] for i in range(8)]
    prev_cursor = [None, None]
    prev_gui_mode = None
    prev_sel_piece = [None, None]

    reset_board(board)
    display_entire_board(board, cursor, gui_mode, sel_piece)
    display_game_state(board, player, move_number, move_history)
    while(1):
        display_board(board, cursor, gui_mode, sel_piece, prev_board, prev_cursor, prev_gui_mode, prev_sel_piece)
        for row in range(8):
            for col in range(8):
                prev_board[row][col] = board[row][col]
        prev_cursor = [cursor[0], cursor[1]]
        prev_gui_mode = gui_mode
        prev_sel_piece = [sel_piece[0], sel_piece[1]]

        key = await_input(KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_EXE, KEY_OK, KEY_BACK)
        
        if key == KEY_LEFT and cursor[1] > 0:
            cursor[1] -= 1
        elif key == KEY_RIGHT and cursor[1] < 7:
            cursor[1] += 1
        elif key == KEY_UP and cursor[0] > 0:
            cursor[0] -= 1
        elif key == KEY_DOWN and cursor[0] < 7:
            cursor[0] += 1
        elif key == KEY_EXE or key == KEY_OK:
            if gui_mode == SELECT and piece_color(board[cursor[0]][cursor[1]]) == player:
                gui_mode = PLACE
                sel_piece = [cursor[0], cursor[1]]
            elif gui_mode == PLACE:
                if validate_move(board, sel_piece, cursor, move_history):
                    gui_mode = SELECT

                    move_history.append(board[sel_piece[0]][sel_piece[1]]
                        + str(sel_piece[0]) + str(sel_piece[1]) + str(cursor[0]) + str(cursor[1]))
                    make_move(board, sel_piece, cursor)
                    
                    if board[cursor[0]][cursor[1]][1] == "p":
                        if (cursor[0] == 0 and player == WHITE) or (cursor[0] == 7 and player == BLACK):
                            promote_piece(board, cursor)
                    
                    if player == WHITE:
                        player = BLACK
                    else:
                        player = WHITE
                        move_number += 1
                    display_game_state(board, player, move_number, move_history)
        elif key == KEY_BACK:
            gui_mode = SELECT


main()
