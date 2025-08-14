import os
import pandas as pd
import random
from pos import Verb, Noun, Adjective

class ExcelMaker:

    def __init__(self, start_chapter, end_chapter):
        self.start_chapter = start_chapter
        self.end_chapter = end_chapter
        self.workbook_name = 'All_Word_Forms.xlsx'

        words_per_chapter = [8, 32, 33, 32, 33, 32, 32, 32, 34, 33, 32, 32, 32, 32, 32, 32, 32, 32, 32, 16] # new words learnt per chapter

        self.w = self.getWords()
        self.word_locations = [sum(words_per_chapter[:start_chapter - 1]), sum(words_per_chapter[:end_chapter])]

        info = {}
        info.update(self.getVerbsExcel())
        info.update(self.getNounsExcel())
        info.update(self.getAdjectivesExcel())
        info.update(self.getOtherWordsExcel())

        self.writeToExcel(info)

        # Turn into flashcard sring and chuck into excel then copy it into a .txt file
        # self.makeFlashCards(['Verbs.xlsx', 'Nouns.xlsx'])

    def getVerbsExcel(self):
        w = self.w
        locs = self.word_locations

        cols = ['Word', 'Definition', 'Present', 'Future', 'Aorist (A)', 'Perfect (A)', 'Perfect (P)', 'Aorist (P)']
        all_verbs = [[str(w[col][i]) for col in cols] for i in range(locs[0], locs[1]) if w['PoS'][i] == 'V']

        vs = {'Word': [], 'Definition': []}
        for verb in all_verbs:  # done 0 - 74

            v_info = [elem if elem != 'nan' else None for elem in verb] # Replace nan with None
            v = Verb(*v_info)
            self.addParsings(vs, v.conjugations, verb[0], verb[1][2:])

        return {'Verbs': vs}
        #self.writeToExcel('Verbs', vs)

    def getNounsExcel(self):
        w = self.w
        locs = self.word_locations

        cols = ['Word', 'Definition', 'Articles/NNS', 'Genitives', 'NFS/DXP']
        nouns = [[w[col][i] for col in cols] for i in range(locs[0], locs[1]) if w['PoS'][i] == 'N']

        ns = {'Word': [], 'Definition': []}
        for n in nouns:  # done 0 - 93
            n_dec = Noun(*n)
            self.addParsings(ns, n_dec.declensions, n[0], n[1])

        return {'Nouns': ns}
        #self.writeToExcel('Nouns', ns)

    def getAdjectivesExcel(self):
        w = self.w
        locs = self.word_locations

        cols = ['Word', 'Definition', 'Articles/NNS', 'Genitives', 'NFS/DXP']
        adjectives = [[w[col][i] for col in cols] for i in range(locs[0], locs[1]) if w['PoS'][i] == 'Adj']
        
        adjs = {'Word': [], 'Definition': []}
        for a in adjectives:  # done 0 - 93
            adj_dec = Adjective(*a)
            self.addParsings(adjs, adj_dec.declensions, a[0], a[1])

        return {'Adjectives': adjs}
        #self.writeToExcel('Adjectives', adjs)

    def getOtherWordsExcel(self):
        w = self.w
        locs = self.word_locations

        other_words = [[w['Word'][i], w['Definition'][i], w['PoS'][i]] for i in range(locs[0], locs[1]) if w['PoS'][i] not in ['N', 'V', 'Adj']]

        o = {'Word': [], 'Definition': [], 'PoS': []}
        for wd in other_words:
            o['Word'].append(wd[0])
            o['Definition'].append(wd[1])
            o['PoS'].append(wd[2])
        
        return {'Other': o}
        #self.writeToExcel('Other', o)

    def addParsings(self, word_dict, parsings, word, definition):
        word_dict['Word'].append(word)
        word_dict['Definition'].append(definition)

        keys = list(word_dict.keys())[2:]   # dont include word and definition

        for parse, word in parsings.items():
            if parse in keys: keys.remove(parse)                     # remove the non-new keys you've done 
            else: word_dict[parse] = ['' for i in range(len(word_dict['Word']) - 1)]
            word_dict[parse].append(word)

        for parse in keys: word_dict[parse].append('')    # add '' for all the keys not added to

    def getWords(self):
        return pd.read_excel('principal_parts.xlsx', sheet_name='Words', engine='openpyxl')

    def makeFlashCards(self, xl_files: list,randomise=False, random_number=0):
        s = '' # flashcard string    

        for xl_file in xl_files:
            data = pd.read_excel(xl_file)
            for i in range(len(data['Word'])):
                lexical_form = data['Word'][i]
                definition = data['Definition'][i]
                s += f'{lexical_form}\nLexical Form: {definition}\n\n'  # always add the lexical form

                for conj in data.keys()[2:]:    # dont include word and definition in the keys
                    word_conjugated = data[conj][i]
                    if str(word_conjugated) == 'nan': continue
                    s += f'{word_conjugated}\n{conj}: {definition}\n\n'

        output = []
        for i in range((len(s) // 32000) + 1):
            output.append(s[i * 32000:(i + 1) * 32000])

        d = {'Output': output}    
        self.writeToExcel('Output.xlsx', d)

    def writeToExcel(self, info: dict):
        writer = pd.ExcelWriter(self.workbook_name, engine='xlsxwriter')
        for sheetName, data in info.items():
            data_frame = pd.DataFrame(data)
            data_frame.to_excel(writer, index=False, sheet_name=sheetName)
        writer.close()

if __name__ == '__main__':
    os.system('cls')
    ExcelMaker(1, 20)   # Given args: start chapter, end chapter

