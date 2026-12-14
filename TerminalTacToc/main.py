print("""
 /$$$$$$$$                                /$$                     /$$
|__  $$__/                               |__/                    | $$
   | $$  /$$$$$$   /$$$$$$  /$$$$$$/$$$$  /$$ /$$$$$$$   /$$$$$$ | $$
   | $$ /$$__  $$ /$$__  $$| $$_  $$_  $$| $$| $$__  $$ |____  $$| $$
   | $$| $$$$$$$$| $$  \__/| $$ \ $$ \ $$| $$| $$  \ $$  /$$$$$$$| $$
   | $$| $$_____/| $$      | $$ | $$ | $$| $$| $$  | $$ /$$__  $$| $$
   | $$|  $$$$$$$| $$      | $$ | $$ | $$| $$| $$  | $$|  $$$$$$$| $$
   |__/ \_______/|__/      |__/ |__/ |__/|__/|__/  |__/ \_______/|__/                                                         
                                                                     
 /$$$$$$$$               /$$$$$$$$                                   
|__  $$__/              |__  $$__/                                   
   | $$  /$$$$$$   /$$$$$$$| $$  /$$$$$$   /$$$$$$                   
   | $$ |____  $$ /$$_____/| $$ /$$__  $$ /$$__  $$                  
   | $$  /$$$$$$$| $$      | $$| $$  \ $$| $$$$$$$$                  
   | $$ /$$__  $$| $$      | $$| $$  | $$| $$_____/                  
   | $$|  $$$$$$$|  $$$$$$$| $$|  $$$$$$/|  $$$$$$$                  
   |__/ \_______/ \_______/|__/ \______/  \_______/                                                      
""")
tic_tac_toe = \
""" 1 ## 2 ## 3
#############
 4 ## 5 ## 6
#############
 7 ## 8 ## 9"""
SEATS = ["1","2","3","4","5","6","7","8","9"]

GAME_OVER = False
PLAYS = [[1,2,3],[4,5,6],[7,8,9], #rows
         [1,4,7],[2,5,8],[3,6,9], #columns
         [1,5,9],[3,5,7]] #diagonals

X = []
O = []
WINNER = ""
def check_winner() -> bool | None:
    """Retunrs true if there is a winner and changes WINNER to string of who wins X or O"""
    global GAME_OVER
    global WINNER
    for s in PLAYS:
        if check_nums(X, s) :
            WINNER = "X"
            GAME_OVER = True
            return True

        if check_nums(O, s) :
            WINNER = "O"
            GAME_OVER = True
            return True

    return None

def check_nums(players: list, s: list) -> bool:
    return set(s).issubset(players)

def print_game():
    global tic_tac_toe
    for i in range(len(SEATS)):
        place = str(i+1)
        value = SEATS[i]
        tic_tac_toe = tic_tac_toe.replace(place, value)
    print(tic_tac_toe)

def play(p : list, p_name):
    print_game()
    place = None

    while place is None:
        try:
            input_ = int(input(f"{p_name} -> "))
        except ValueError:
            print("Invalid input! -> [1, 9]")
        else:
            if input_ not in X and place not in O:
                place = input_
            else: print("Place taken!")

    p.append(place)
    SEATS[place-1] = p_name

while not GAME_OVER:
    play(X, "X")

    if check_winner():
        break
    play(O, "O")

    check_winner()

print_game()
print("GAME OVER")
print(WINNER + " WINS")