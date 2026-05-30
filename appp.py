from flask import Flask, request, jsonify, render_template
import math

app = Flask(__name__)

H, A = 'X', 'O'   # Human and AI

# ✅ Check winner
def winner(board):
    wins = [
        [0,1,2],[3,4,5],[6,7,8],
        [0,3,6],[1,4,7],[2,5,8],
        [0,4,8],[2,4,6]
    ]
    for w in wins:
        if board[w[0]] == board[w[1]] == board[w[2]] != ' ':
            return board[w[0]]
    if ' ' not in board:
        return 'tie'
    return None


# ✅ Minimax with Alpha-Beta
def minimax(board, is_max, alpha, beta, depth=0):
    res = winner(board)

    if res == A:
        return 10 - depth
    if res == H:
        return depth - 10
    if res == 'tie':
        return 0

    if is_max:
        best = -math.inf
        for i in range(9):
            if board[i] == ' ':
                board[i] = A
                score = minimax(board, False, alpha, beta, depth+1)
                board[i] = ' '
                best = max(best, score)
                alpha = max(alpha, best)
                if beta <= alpha:
                    break
        return best

    else:
        best = math.inf
        for i in range(9):
            if board[i] == ' ':
                board[i] = H
                score = minimax(board, True, alpha, beta, depth+1)
                board[i] = ' '
                best = min(best, score)
                beta = min(beta, best)
                if beta <= alpha:
                    break
        return best


# ✅ AI move
def ai_move(board):
    best_score = -math.inf
    best_move = None

    for i in range(9):
        if board[i] == ' ':
            board[i] = A
            score = minimax(board, False, -math.inf, math.inf)
            board[i] = ' '

            if score > best_score:
                best_score = score
                best_move = i

    if best_move is not None:
        board[best_move] = A


# ✅ Home route
@app.route("/")
def home():
    return render_template("index.html")


# ✅ Move route
@app.route("/move", methods=["POST"])
def move():
    data = request.get_json()   # ✅ safer

    if not data:
        return jsonify({"error": "No data"}), 400

    board = data.get("board")
    move_index = data.get("move")

    # ✅ Validation
    if not isinstance(board, list) or len(board) != 9:
        return jsonify({"error": "Invalid board"}), 400

    if not isinstance(move_index, int) or not (0 <= move_index < 9):
        return jsonify({"error": "Invalid move"}), 400

    if board[move_index] != ' ':
        return jsonify({"error": "Cell already filled"}), 400

    # ✅ Human move
    board[move_index] = H

    result = winner(board)

    # ✅ AI move
    if not result:
        ai_move(board)
        result = winner(board)

    return jsonify({
        "board": board,
        "winner": result
    })


# ✅ Run app
if __name__ == "__main__":
    app.run(debug=True)