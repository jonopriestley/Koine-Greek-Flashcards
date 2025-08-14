import os
import random
import pandas as pd

class Game:

    def __init__(self):
        os.system('cls')
        self.chapers = self.getChapters()
        self.verbs = pd.read_excel('All_Word_Forms.xlsx', sheet_name='Verbs', engine='openpyxl')
        self.conjs = list(self.verbs.keys()[2:])    # skip over the lexical form and the definition
        self.rows = self.getGetValidRows()  # since all cols take the length of the first column
        self.words_done = []
        self.moods = ['I', 'M', 'N', 'P', 'S']
    
    def runSingleGame(self):
        choice = self.getGameChoice()
        if choice == 'q': return True

        mood = self.getRandomMood()
        word, row = self.getRandomWord(mood)
        guess = self.getGuess(word)
        self.displayResult(word, row, guess)

        return False

    def play(self):
        os.system('cls')
        
        while True:
            q = self.runSingleGame()
            if q: break
    
    def getChapters(self):
        choice = input('Input chapters to practice: ').split(',')
        if len(choice) == 1 and choice[0] == '': return [i for i in range(1, 21)]

        chapters = []
        for elem in choice:

            if '-' not in elem:
                chapters.append(int(elem))
                continue

            start = int(elem.split('-')[0])
            end = int(elem.split('-')[1])
            chapter_group = list(range(start, end + 1))
            chapters += chapter_group

        return chapters

    def getGetValidRows(self):
        verbs_per_chapter = [0, 15, 1, 11, 1, 17, 11, 19, 0, 5, 31, 0, 0, 16, 26, 0, 3, 9, 32, 4]
        chapter_start_row = [sum(verbs_per_chapter[:i]) for i in range(20)]
        chapter_end_row = [sum(verbs_per_chapter[:i+1]) for i in range(20)]
        valid_rows = []
        for c in self.chapers:
            start = chapter_start_row[c - 1]
            end = chapter_end_row[c - 1]
            valid_rows += [i for i in range(start, end)]

        return valid_rows

    def getGameChoice(self):
        choice = input('Enter \'q\' to quit or press enter to continue...')
        os.system('cls')
        return choice
    
    def getRandomMood(self):
        return random.choice(self.moods)

    def getRandomWord(self, mood):
        # Get word that is correct mood and isnt blank
        valid_conjs = list(filter(lambda x: x[4] == mood, self.conjs))
        while True:
            conj = random.choice(valid_conjs)
            row = random.choice(self.rows)
            word = str(self.verbs[conj][row])
            if word not in ['', 'nan']: return word, row

    def getAllValidConjugations(self, word, row):
        valid_list = list(filter(lambda c: self.verbs[c][row] == word, self.conjs))
        valid_list = str(valid_list)[1:-1].replace('\'', '')    # remove all '' markers from the words and remove hte ] and [
        return valid_list

    def getGuess(self, word):
        guess = input(f'Word: {word}\nConjugation: V-')
        return guess
    
    def getConjugationFromGuess(self, guess, row):
        is_valid_conjugation = (f'V-{guess}' in self.conjs)
        if is_valid_conjugation: return str(self.verbs[f'V-{guess}'][row]).replace('nan', '')
        return 'nothing (invalid conjugation parameters given)'
    
    def displayResult(self, word, row, guess):
        base_word = self.verbs['Word'][row]
        definition = self.verbs['Definition'][row]
        all_valid_answers = self.getAllValidConjugations(word, row)
        your_answer = self.getConjugationFromGuess(guess, row) # Get what your given answer would evaluate to

        max_len = max(len(base_word), len(definition), len(all_valid_answers), len(your_answer))
        def_bars = (30 + max_len) * '-'

        sp = '   '

        result_info = f'\n{def_bars}\n{sp}CORRECT ANSWER\n{def_bars}\n{sp}Word: {base_word}\n{sp}Def:  {definition}\n{sp}Conj: {all_valid_answers}'

        if your_answer != word:
            result_info += f'\n\n{sp}YOUR GUESS\n{sp}Conj: V-{guess}\n{sp}Word: {your_answer}'
            result_info = result_info.replace('CORRECT', 'INCORRECT')

        result_info += f'\n{def_bars}\n'
        print(result_info)

if __name__ == '__main__':
    g = Game()
    g.play()