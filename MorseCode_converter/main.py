morse_dict = {
    "A": ".-",
    "B": "-...",
    "C": "-.-.",
    "D": "-..",
    "E": ".",
    "F": "..-.",
    "G": "--.",
    "H": "....",
    "I": "..",
    "J": ".---",
    "K": "-.-",
    "L": ".-..",
    "M": "--",
    "N": "-.",
    "O": "---",
    "P": ".--.",
    "Q": "--.-",
    "R": ".-.",
    "S": "...",
    "T": "-",
    "U": "..-",
    "V": "...-",
    "W": ".--",
    "X": "-..-",
    "Y": "-.--",
    "Z": "--..",
    "0": "-----",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
}

banner = \
"""
╔╦╗╔═╗╦═╗╔═╗╔═╗╔═╗ ╔═╗╔═╗╔╦╗╔═╗
║║║║ ║╠╦╝║╣ ╚═╗║╣  ║  ║ ║ ║║║╣ 
╩ ╩╚═╝╩╚═╚═╝╚═╝╚═╝o╚═╝╚═╝═╩╝╚═╝
╔═╗╔═╗╔╗╔╔═╗╦═╗╔═╗╔╦╗╔═╗╦═╗    
║ ╦║╣ ║║║║╣ ╠╦╝╠═╣ ║ ║ ║╠╦╝    
╚═╝╚═╝╝╚╝╚═╝╩╚═╩ ╩ ╩ ╚═╝╩╚═                                                        
"""

print(banner)

run=True

while run:
    string = input("Enter a string to convert\n")
    spaces = input("Remove spaces: y/n\n")

    morse_string = ""
    string = string.upper()
    if spaces == "y":
        spaces = spaces.replace(" ", "")

    for char in string:
        if char != " ":
            morse_string += morse_dict[char]
        else:
            morse_string += " "

    print(morse_string)
    leave = input("Want to continue? y/n\n")
    if leave == "n":
        run = False