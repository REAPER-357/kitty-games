Kitty Games content packs. Drop any of these files in this folder and the games pick them up
automatically the next time the app loads. All three are optional.

words.json      Extra words for Hangman, Memory Match, Word Search and Word Scramble.
                {"source":"Where the words came from","items":[{"w":"planet","d":"A large round object that orbits a star"}]}
                w = 4 to 9 lowercase letters (a-z). d = a short meaning, 90 characters or fewer.

wordlist.json   Valid words for Word Ladder (3 to 6 letters).
                {"source":"Where the words came from","items":["cat","cot","cog","dog"]}

trivia.json     Extra Quick Quiz questions.
                {"source":"Where the questions came from","items":[{"c":"Science","q":"Question?","o":["A","B","C","D"],"a":0,"e":"Why A is right."}]}
                o = exactly four options. a = the position of the right option, 0 to 3.

The "source" text shows as a credit in Settings. Build trivia.json with tools/make_trivia_pack.py.
