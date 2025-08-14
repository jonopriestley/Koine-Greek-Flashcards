
import os
import pandas as pd
import random

class Verb:

    def __init__(self, word, definition, part_pres=None, part_fut=None, part_aor_act=None, part_perf_act=None, part_perf_pas=None, part_aor_pas=None):
        self.word = word
        self.definition = definition

        self.prepositions = self.getPrepositions()
        self.base_word = self.removePrepositions(self.word)

        self.conjugations = {}  # All conjugations of the word

        self.part_pres = part_pres
        self.part_fut = part_fut
        self.part_aor_act = part_aor_act
        self.part_aor_pas = part_aor_pas    
        self.part_perf_act = part_perf_act
        self.part_perf_pas = part_perf_pas

        self.verbal_stems = {
            'διδωμι': ['διδο', 'δο'],
            'ἱστημι': ['ἱστα', 'στα'],
            'τιθημι': ['τιθε', 'θε']
        }


        self.perfect_replacements = {
            'σθ': {'π': 'φθ', 'κ': 'χθ', 'σ': 'σθ', 'ν': 'νθ'},
            'μ': {'π': 'μμ', 'κ': 'γμ', 'σ': 'σμ', 'ν': 'σμ'},
            'σ': {'π': 'ψ', 'κ': 'ξ', 'σ': 'σ', 'ν': 'periphrastic'},
            'τ': {'π': 'πτ', 'κ': 'κτ', 'σ': 'στ', 'ν': 'ντ'}
        }

        self.has_verbal_stem = self.part_pres in self.verbal_stems.keys()
        self.is_mi = self.part_pres.endswith('μι')
        self.is_other_mi = self.is_mi and not self.part_pres.endswith('υμι')

        if self.isEimi(): return

        self.stem_pres = self.getStemPresent()
        self.stem_fut = self.getStemFuture()
        self.stem_aor_act = self.getStemAoristActive()
        self.stem_aor_pas = self.getStemAoristPassive()
        self.stem_perf_act = self.getStemPerfectActive()
        self.stem_perf_pas = self.getStemPerfectPassive()

        self.indicatives = self.makeIndicative()
        self.infinitives = self.makeInfinitive()
        self.imperatives = self.makeImperative()
        self.participles = self.makeParticiple()
        self.subjunctives = self.makeSubjunctive()

        self.addPrepositions()

    def getStemPresent(self, word=None):
        full_word = word if word != None else self.part_pres

        endings = ['ω', 'ομαι', 'μι', 'μαι', 'α']
        end = list(filter(lambda x: full_word.endswith(x), endings))[0]

        mi_stems = {'ἱημι': 'ἱε', 'πιμπλημι': 'πιμπλα', 'φημι': 'φα'}

        is_perfect_only = end in ['μαι', 'α']
        is_middle_only = full_word.endswith('μαι')  # either -ομαι or -μαι
        
        if (full_word in mi_stems.keys()): stem = mi_stems[full_word]
        elif (full_word in self.verbal_stems.keys()): stem = self.verbal_stems[self.part_pres][0]
        else: stem = full_word.removesuffix(end)
        
        base_stem = 'εἰδ' if full_word == 'οἰδα' else stem

        info = {
            'stem': stem,
            'base_stem': base_stem,
            'is_middle_only': is_middle_only,
            'is_perfect_only': is_perfect_only
        }

        return info

    def getStemFuture(self):
        if self.part_fut in [None, '', '-']: return None
        return self.getStemPresent(self.part_fut)

    def getStemAoristActive(self, word=None):
        # If it's normal then the present stem just gets changed 
        full_word = self.part_aor_act if word == None else word

        if full_word in [None, '', '-']: return None

        endings = ['α', 'αμην', 'ον', 'ομην', 'ην', 'ων']
        odd_endings = ['ην', 'ων']

        end_list = list(filter(lambda x: full_word.endswith(x), endings))
        if len(end_list) == 0: raise ValueError(f'Illegal verb {full_word}')
        end = end_list[0]
        
        if end in odd_endings: end = 'ν'
        stem = full_word.removesuffix(end)
        base_stem = self.removeAugment(stem) if (self.part_pres not in self.verbal_stems.keys()) else self.verbal_stems[self.part_pres][1]

        info = {
            'stem': stem,
            'base_stem': base_stem,
            'is_middle_only': full_word.endswith('μην'),
            'is_second_aorist': full_word.endswith('ον') or full_word.endswith('ομην') or full_word.endswith('γνων')
        }

        return info

    def getStemPerfectActive(self):
        if self.part_perf_act in [None, '', '-']: return None
        is_middle_only = self.part_perf_act.endswith('μαι')
        stem = self.part_perf_act[:-3] if is_middle_only else self.part_perf_act[:-1]
        
        if is_middle_only and stem[-1] == 'σ':
            stem = stem[:-1] + 'ζ'  # letter chosen to stand in for that group
            pres = self.getStemPresent()
            if pres != None and pres['stem'][-1] in ['μ', 'ν']: stem = stem[:-1] + 'ν'
        
        info = {
            'stem': stem,
            'is_middle_only': is_middle_only
        }
        return info    # stem, is_middle_only  
        
    def getStemPerfectPassive(self):
        if self.part_perf_pas in [None, '', '-']: return None
        stem = self.part_perf_pas[:-3] # remove the μαι

        simple_endings = {'μ': 'π', 'γ': 'κ'}
        if stem[-1] in simple_endings.keys(): return {'stem': stem[:-1] + simple_endings[stem[-1]]}
        if stem[-1] != 'σ': return {'stem': stem} 

        pres = self.getStemPresent()
        perf_act = self.getStemPerfectActive()

        if perf_act != None and perf_act['stem'][-1] in ['τ', 'δ', 'θ', 'ζ']: pass
        elif pres != None and pres['stem'][-1] in ['μ', 'ν']: stem = stem[:-1] + 'ν'

        info = {'stem': stem} 
        return info   
    
    def getStemAoristPassive(self, word=None):
        full_word = self.part_aor_pas if word == None else word
        if full_word in [None, '', '-']: return None

        stem = full_word[:-2]  # remove the ην

        info = {
            'stem': stem,
            'base_stem': self.removeAugment(stem)
        }

        return info
    
    def removeAugment(self, word: str):
        first_letter = word[0]
        pres_first_letter = self.part_pres[0]

        ### Edge cases ###
        if word[:2] in ['εὐ', 'εὑ']: return word
        if word[:2] in ['ηὐ', 'ηὑ']: return pres_first_letter + word[1:]

        if word[0] == 'ἰ': return word
        if self.part_pres == 'λεγω' and word[:3] == 'εἰπ': return word
        if self.part_pres == 'ὁραω' and word[:3] == 'εἰδ': return word[1:]
        if self.part_pres == 'οἰδα' and word[:3] == 'οἰδ': return 'εἰδ'
        if self.part_pres == 'ἱημι' and word[:2] == 'ἡκ': return 'ἑ' + word[1:]
        if word[:2] == 'εἱ': return 'ἑ' + word[2:]

        ### Normal ###
        consonants = ['β', 'γ', 'δ', 'ζ', 'θ', 'κ', 'λ', 'μ', 'ν', 'ξ', 'π', 'σ', 'τ', 'φ', 'χ', 'ψ']
        if first_letter == 'ἐ' and word[1] in consonants: return word[1:]
        if word[:3] == 'ἐρρ': return 'ῥ' + word[3:]
        if first_letter != 'ἐ' and pres_first_letter in consonants: return word[1:]   # for words like ἠθελησα

        aor_map = {
            'ἠ': ['ἐ', 'ἀ', 'ἠ'],
            'ἡ': ['ἑ', 'ἁ', 'ἡ'],
            'ᾐ': ['αἰ'],
            'ᾑ': ['αἱ'],
            'ὠ': ['ὀ'],
            'ὡ': ['ὁ'],
            'ᾠ': ['οἰ'],
            'ᾡ': ['οἱ']
        }

        vowels_stripped = {
            'ἀ': 'α',
            'ἐ': 'ε',
            'ἠ': 'η',
            'ἁ': 'α',
            'ἑ': 'ε',
            'ἡ': 'η'
        }
        
        vowel_ls = aor_map[first_letter]

        if len(vowel_ls) == 1: return vowel_ls[0] + word[1:]

        letter_is_diphthong = pres_first_letter not in vowels_stripped.keys() # if it's a diphthong start
        
        if letter_is_diphthong:
            stripped = [vowels_stripped[v] for v in vowel_ls]
            if pres_first_letter not in stripped: raise ValueError(f'Process not programmed yet for {word}') 
            return vowel_ls[stripped.index(pres_first_letter)] + word[1:]   # Return word with same start letter as diphthong (with correct breathing)
        
        first_letter_stripped = vowels_stripped[pres_first_letter]
        for v in vowel_ls:
            v_stripped = vowels_stripped[v]
            if v_stripped == first_letter_stripped: return v + word[1:]

        raise ValueError(f'Illegal word {word}')

    def isEimi(self):
        # TODO Add more when updating others
        if self.part_pres != 'εἰμι': return False

        conjs = ['V-PAI-1S', 'V-PAI-2S', 'V-PAI-3S', 'V-PAI-1P', 'V-PAI-2P', 'V-PAI-3P',
                'V-FAI-1S', 'V-FAI-2S', 'V-FAI-3S', 'V-FAI-1P', 'V-FAI-2P', 'V-FAI-3P',
                'V-IAI-1S', 'V-IAI-2S', 'V-IAI-3S', 'V-IAI-1P', 'V-IAI-2P', 'V-IAI-3P',
                'V-PAN',
                'V-PAM-2S', 'V-PAM-3S', 'V-PAM-2P', 'V-PAM-3P']

        for c in conjs: self.conjugations[c] = ''

        ind = ['εἰμι', 'εἰ', 'ἐστιν', 'ἐσμεν', 'ἐστε', 'εἰσιν', 'ἐσομαι', 'ἐσῃ', 'ἐσται', 'ἐσομεθα', 'ἐσεσθε', 'ἐσονται', 'ἠμην', 'ἠς', 'ἠν', 'ἠμεν', 'ἠτε', 'ἠσαν']
        inf = ['εἰναι']
        imp = ['ἰσθι', 'ἐστω', 'ἐστε', 'ἐστωσαν']

        eimi = ind + inf + imp

        for i, word in enumerate(eimi): self.conjugations[conjs[i]] = word

        middle_endings = ['ος', 'ον', 'ου', 'ῳ', 'οι', 'ους', 'ων', 'οις',                   # Masculine
                          'η',  'ην', 'ης', 'ῃ', 'αι', 'ας',  'ων', 'αις',                   # Feminine
                          'ον', 'ον', 'ου', 'ῳ', 'α',  'α',   'ων', 'οις']                   # Neuter
        
        part = [['ὠν',  'ὀντα',  'ὀντος', 'ὀντι', 'ὀντες', 'ὀντας', 'ὀντων', 'οὐσιν',  # Masculine
                'οὐσα', 'οὐσαν', 'οὐσης', 'οὐσῃ', 'οὐσαι', 'οὐσας', 'οὐσων', 'οὐσαις', # Feminine
                'ὀν',   'ὀν',    'ὀντος', 'ὀντι', 'ὀντα',  'ὀντα',  'ὀντων', 'οὐσιν'], # Neuter
            ['ὀμεν' + end for end in middle_endings],
            ['ὀμεν' + end for end in middle_endings]]

        for i in range(72):
            voice = ['A', 'M', 'P'][i // 24]
            case = ['N', 'A', 'G', 'D'][i % 4]
            gender = ['M', 'F', 'N'][(i % 24) // 8]
            number = ['S', 'P'][(i % 8) // 4]
            c = f'V-P{voice}P-{case}{gender}{number}'
            self.conjugations[c] = part[i // 24][i % 24]

        return True

    def getPrepositions(self):
        if '+' in self.word: return self.word.replace(' ', '').split('+')[:-1]
        return ''

    def removePrepositions(self, word: str):
        "Returns a word without prepositions"
        if word == None: return word
        if '+' in word: return word.replace(' ', '').split('+')[-1]
        return word

    def isLiquid(self, word: str):
        return word[-1] in ['λ', 'ρ', 'μ', 'ν']

    def combinePreposition(self, preposition: str, word: str):
        if word == '': return ''

        # Last step before returning the conjugated word
        smooth_vowels = ['ἀ', 'ἐ', 'ἠ', 'ἰ', 'ὀ', 'ὐ', 'ὠ', 'ᾀ', 'ᾐ', 'ᾠ']
        rough_vowels = ['ἁ', 'ἑ', 'ἡ', 'ἱ', 'ὁ', 'ὑ', 'ὡ', 'ᾁ', 'ᾑ', 'ᾡ']
        normal_vowels = ['α', 'ε', 'η', 'ι', 'ο', 'υ', 'ω', 'ᾳ', 'ῃ', 'ῳ']
        vowels = smooth_vowels + rough_vowels + normal_vowels
        elisions = {
            'ἀνα': 'ἀν',
            'ἀπο': 'ἀπ',
            'δια': 'δι',
            'ἐπι': 'ἐπ',
            'ἐκ': 'ἐξ',
            'κατα': 'κατ',
            'μετα': 'μετ',
            'παρα': 'παρ',
            'ὑπο': 'ὑπ'
        }

        consonant_shifts = {
            'συν': [('πβφμ', 'συμ'), ('κγχ', 'συγ'), ('λ', 'συλ'), ('σ', 'συ')]
        }

        if preposition in consonant_shifts.keys():
            info = consonant_shifts[preposition]
            for elem in info:
                if word[0] in elem[0]: return self.fixBreathingMarks(elem[1] + word)
                
        if (word[0] not in vowels) or (preposition not in elisions.keys()): return self.fixBreathingMarks(preposition + word)
        
        elided_preposition = elisions[preposition]

        # Aspirate if needed
        aspirations = {'τ': 'θ', 'π': 'φ'}
        if elided_preposition[-1] in ['τ', 'π'] and (word[0] in rough_vowels or (word[0] in normal_vowels and word[1] in rough_vowels)):
            elided_preposition = elided_preposition[:-1] + aspirations[elided_preposition[-1]] # make aspirated

        combination = elided_preposition + word
        return self.fixBreathingMarks(combination)

    def addPrepositions(self):
        "Adds the preposition/s to every word in the conjugation dictionary"
        for k in self.conjugations.keys():
            for prep in self.prepositions[::-1]: self.conjugations[k] = self.combinePreposition(prep, self.conjugations[k])

    def fixBreathingMarks(self, word: str):
        breathing_vowels = ['ἀ', 'ἁ', 'ἐ', 'ἑ', 'ἠ', 'ἡ', 'ἰ', 'ἱ', 'ὀ', 'ὁ', 'ὐ', 'ὑ', 'ὠ', 'ὡ']
        vowels = ['α', 'ε', 'η', 'ι', 'ο', 'υ', 'ω']

        for i, v in enumerate(breathing_vowels):
            word = word[:2] + word[2:].replace(v, vowels[i // 2])   # dont remove marks from first two letters

        word = word[0] + word[1:].replace('ῥ', 'ρ')
        
        return word

    def lengthenLetter(self, letter):
        lengthened_letters = {
            'ε': 'η',
            'α': 'η',
            'ο': 'ω'
        }

        if letter not in lengthened_letters.keys(): return letter

        return lengthened_letters[letter]

    def oddAoristEndings(self, stem: str, voice: str, mood: str, a_endings: list):
        "Attaches aorist endings to Βαινω and Γινωσκω"

        word_idx = ['βαινω', 'γινωσκω'].index(self.part_pres)   # Expect these to be the only two words that use this function

        endings = {
            'AI': [['ην', 'ης', 'η', 'ημεν', 'ητε', 'ησαν'], ['ων', 'ως', 'ω', 'ωμεν', 'ωτε', 'ωσαν']],
            'MI': [['ημην', 'ου', 'ητο', 'ημεθα', 'ησθε', 'ηντο'], ['ωμην', 'ω', 'ωτο', 'ωμεθα', 'ωσθε', 'ωντο']],
            'AM': [['ηθι', 'ητω', 'ητε', 'ητωσαν'], ['ωθι', 'ωτω', 'ωτε', 'ωτωσαν']],   # missing 3rd person
            'MM': [['ου', 'ησθω', 'ησθε', 'ησθωσαν'], ['ω', 'ωσθω', 'ωσθε', 'ωσθωσαν']],
            'AN': [['ηναι'], ['ωναι']],
            'MN': [['ησθαι'], ['ωσθαι']],
            'AS': [['ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσιν'], ['ω', 'ῳς', 'ῳ', 'ωμεν', 'ωτε', 'ωσιν']],
            'MS': [['ωμαι', 'ῃ', 'ηται', 'ωμεθα', 'ησθε', 'ωνται'], ['ωμαι', 'ῳ', 'ῳται', 'ωμεθα', 'ωσθε', 'ωνται']]
        }

        v = ['A', 'M', 'P'][voice]
        
        if mood != 'P':
            end = endings[v + mood][word_idx]
            return [stem + e for e in end]
        
        stem = ['β', 'γν'][word_idx]
        return [stem + e for e in a_endings]

    def padConjugations(self, voices: list, conjugations: list, num_forms: int):
        n = int(num_forms / 3)
        idx = 0
        for v in range(3):
            if v not in voices:
                for _ in range(n): conjugations.insert(idx, '')
            idx += n
        return conjugations

    def oddAugments(self, word: str):
        # Words that have difficult to deal with augment rules
        if self.base_word == 'λεγω'    and word[:3] == 'εἰπ':  return word
        if self.base_word == 'ὁραω'    and word[:2] == 'ἰδ':   return 'εἰδ'
        if self.base_word == 'ἐχω'     and word     == 'ἐχ':   return 'εἰχ'
        if self.base_word == 'οἰδα'    and word     == 'οἰδ':  return 'ᾐδ'
        if self.base_word == 'θελω'    and word     == 'θελ':  return 'ἠθελ'
        if self.base_word == 'δυναμαι' and word     == 'δυνα': return 'ἠδυνα'
        return False

    def addAugment(self, word: str):

        if word == '': return ''

        odd_augment = self.oddAugments(word)
        if odd_augment: return odd_augment

        # Unaffected vowel at the start
        unchanged_vowels = ['ἠ', 'ἰ', 'ὐ', 'ὠ', 'ἡ', 'ἱ', 'ὑ', 'ὡ', 'ᾐ', 'ᾠ', 'ᾑ', 'ᾡ', 'ηὐ', 'ηὑ']
        if any(word.startswith(v) for v in unchanged_vowels): return word
 
        # Consonant at the start
        consonants = ['β', 'γ', 'δ', 'ζ', 'θ', 'κ', 'λ', 'μ', 'ν', 'ξ', 'π', 'σ', 'τ', 'φ', 'χ', 'ψ']
        if word[0] in consonants: return self.fixBreathingMarks(f'ἐ{word}')

        # Rho at the start behaves slightly differently
        rhos = ['ρ', 'ῥ']
        if word[0] in rhos: return self.fixBreathingMarks(f'ἐρ{word}')

        augments = {
            'εἰ': 'ᾐ',
            'αἰ': 'ᾐ',
            'οἰ': 'ᾠ',
            'εἱ': 'ᾑ',
            'αἱ': 'ᾑ',
            'οἱ': 'ᾡ',
            'εὐ': 'ηὐ',
            'αὐ': 'ηὐ',
            'εὑ': 'ηὑ',
            'αὑ': 'ηὑ',
            'ἐ': 'ἠ',
            'ἀ': 'ἠ',
            'ὀ': 'ὠ',
            'ἑ': 'ἡ',
            'ἁ': 'ἡ',
            'ὁ': 'ὡ'
        }

        # Start with a diphthong
        if word[:2] in augments.keys(): return augments[word[:2]] + word[2:]

        # Start with a single vowel
        if word[0] in augments.keys():  return augments[word[0]]  + word[1:]

        raise ValueError(f'Illegal word {word}. Check breathing marks are correct.')

    def getContractLetter(self, word: str):
        # Check if it's a contract verb and what type
        if word[-1] not in ['ε', 'α', 'ο']: return ''
        return word[-1]

    def makeContractEndings(self, p_endings_normal: list):
        "Creates the full present endings for all three contract vowels. Won't work for present indicative or subjunctive."

        contractions = {
            'ε': [('ου', 'ου'), ('ει', 'ει'), ('ο', 'ου'), ('ω', 'ω'), ('ε', 'ει')],
            'α': [('ου', 'ω'), ('ει', 'α'), ('ο', 'ω'), ('ω', 'ω'), ('ε', 'α')],
            'ο': [('ου', 'ου'), ('ει', 'ου'), ('ο', 'ου'), ('ω', 'ω'), ('ε', 'ου')],
        }

        vowels = ['α', 'ε', 'η', 'ι', 'ο', 'υ', 'ω', 'ᾳ', 'ῃ', 'ῳ']
        
        p_endings_full = [p_endings_normal]
        
        for cv in contractions.keys():
            endings_contracted = []
            
            for voice in p_endings_normal:
                voice_contracted = []
                
                for end in voice:
                    end_full = cv + end
                    n = 1 if (end == '') else 2 if (len(end) == 1 or end[1] not in vowels) else 3 # to either contract with the first letter or the first two

                    for key, val in contractions.items():
                        for tup in val: end_full = end_full[:n].replace(key + tup[0], tup[1]) + end_full[n:]    # contract the start of the ending
                    
                    voice_contracted.append(end_full)
                
                endings_contracted.append(voice_contracted)
            
            p_endings_full.append(endings_contracted)
        
        return p_endings_full

    def makeIndicative(self):
        #                     Active                                          Middle                                                 Passive
        p_endings_normal = [['ω',  'εις', 'ει',  'ομεν',  'ετε',  'ουσιν'], ['ομαι',  'ῃ',   'εται',  'ομεθα',  'εσθε',  'ονται'],  ['ομαι',  'ῃ',   'εται',  'ομεθα',  'εσθε',  'ονται']]
        p_endings_mi =     [['μι', 'ς',   'σιν', 'μεν',   'τε',   'ασιν'],  ['μαι',   'σαι', 'ται',   'μεθα',   'σθε',   'νται'],   ['μαι',   'σαι', 'ται',   'μεθα',   'σθε',   'νται']]
        p_base = p_endings_normal if not self.is_mi else p_endings_mi
        p_endings_e =      [['ω',  'εις', 'ει',  'ουμεν', 'ειτε', 'ουσιν'], ['ουμαι', 'ῃ',   'ειται', 'ουμεθα', 'εισθε', 'ουνται'], ['ουμαι', 'ῃ',   'ειται', 'ουμεθα', 'εισθε', 'ουνται']]
        p_endings_a =      [['ω',  'ᾳς',  'ᾳ',   'ωμεν',  'ατε',  'ωσιν'],  ['ωμαι',  'ᾳ',   'αται',  'ωμεθα',  'ασθε',  'ωνται'],  ['ωμαι',  'ᾳ',   'αται',  'ωμεθα',  'ασθε',  'ωνται']]
        p_endings_o =      [['ω',  'οις', 'οι',  'ουμεν', 'ουτε', 'ουσιν'], ['ουμαι', 'οι',  'ουται', 'ουμεθα', 'ουσθε', 'ουνται'], ['ουμαι', 'οι',  'ουται', 'ουμεθα', 'ουσθε', 'ουνται']]
        p_endings_full = [p_base, p_endings_e, p_endings_a, p_endings_o]

        l_mp_endings = ['μην',  'σο',  'το',  'μεθα',  'σθε',  'ντο']
        i_mp_endings = ['ομην',  'ου', 'ετο',  'ομεθα',  'εσθε',  'οντο'] if not self.is_mi else l_mp_endings

        i_endings_normal = [['ον',  'ες',  'ε', 'ομεν',  'ετε',  'ον'],  i_mp_endings,  i_mp_endings]
        i_endings_full = self.makeContractEndings(i_endings_normal)
        i_endings_full[0][0][2] = 'εν' # change to having a 'ν' at the end (the contract ones don't)

        a_endings_full = [['α', 'ας', 'εν', 'αμεν',  'ατε',  'αν'], ['αμην',  'ω',  'ατο',  'αμεθα',  'ασθε',  'αντο'], ['ην',  'ης',  'η',  'ημεν',  'ητε',  'ησαν']]

        r_endings_full = [['α', 'ας', 'εν', 'αμεν',  'ατε',  'ασιν'], ['μαι',  'σαι',  'ται',  'μεθα',  'σθε',  'νται'], ['μαι',  'σαι',  'ται',  'μεθα',  'σθε',  'νται']]

        l_endings_full = [['ειν', 'εις', 'ει', 'ειμεν',  'ειτε',  'εισαν'], l_mp_endings, l_mp_endings]

        indicatives = self.makeIndicativeForm(p_endings_full, i_endings_full, a_endings_full, r_endings_full, l_endings_full)

        # Create names
        ind = {}
        voices = ['A', 'M', 'P']
        tenses = ['P', 'F', 'I', 'A', 'R', 'L']
        n = 6 * len(tenses) # 6 person, number combos per tense-voice group
        for i, word in enumerate(indicatives):
            voice = voices[i // n]
            tense = ['P', 'F', 'I', 'A', 'R', 'L'][(i % n) // 6]
            number = 'S' if (i % 6 < 3) else 'P'
            person = (i % 3) + 1
            conjugation = f'V-{tense}{voice}I-{person}{number}'

            self.conjugations[conjugation] = ind[conjugation] = word
        
        odd_indicatives = {
            'διδωμι': [('V-IAI-1S', 'ἐδιδουν'), ('V-IAI-2S', 'ἐδιδους'), ('V-IAI-3S', 'ἐδιδου'), ('V-IAI-1P', 'ἐδιδομεν'), ('V-IAI-2P', 'ἐδιδοτε'), ('V-IAI-3P', 'ἐδιδοσαν'), ('V-AMI-2S', 'ἐδου')],
            'τιθημι': [('V-IAI-1S', 'ἐτιθην'), ('V-IAI-2S', 'ἐτιθεις'), ('V-IAI-3S', 'ἐτιθει'), ('V-IAI-1P', 'ἐτιθεμεν'), ('V-IAI-2P', 'ἐτιθετε'), ('V-IAI-3P', 'ἐτιθεσαν'), ('V-AMI-2S', 'ἐθου')],
            'ἱστημι': [('V-PAI-3P', 'ἱστασιν'), ('V-IAI-1S', 'ἱστην'), ('V-IAI-2S', 'ἱστης'), ('V-IAI-3S', 'ἱστη'), ('V-IAI-1P', 'ἱσταμην'), ('V-IAI-2P', 'ἱστατε'), ('V-IAI-3P', 'ἱστασαν'), ('V-AMI-2S', 'ἐστω')],
            'ἱημι': [('V-PAI-2S', 'ἱεις'), ('V-PAI-3S', 'ἱει'), ('V-PAI-3P', 'ἱασιν'), ('V-IAI-1S', 'ἱην'), ('V-IAI-2S', 'ἱης'), ('V-IAI-3S', 'ἱη'), ('V-IAI-1P', 'ἱεμην'), ('V-IAI-2P', 'ἱετε'), ('V-IAI-3P', 'ἱεσαν')],
            'φημι': [('V-PAI-3P', 'φασιν'), ('V-IAI-1S', 'ἐφην'), ('V-IAI-2S', 'ἐφης'), ('V-IAI-3S', 'ἐφη'), ('V-IAI-1P', 'ἐφαμην'), ('V-IAI-2P', 'ἐφατε'), ('V-IAI-3P', 'ἐφασαν')],
            'πιμπλημι': [('V-PAI-3P', 'πιμπλασιν'), ('V-IAI-1S', 'ἐπιμπλην'), ('V-IAI-2S', 'ἐπιμπλης'), ('V-IAI-3S', 'ἐπιμπλ'), ('V-IAI-1P', 'ἐπιμπλαμην'), ('V-IAI-2P', 'ἐπιμπλατε'), ('V-IAI-3P', 'ἐπιμπλασαν')],
            'δεικνυμι': [('V-PAI-2S', 'δεικνυεις')],
            'ὀλλυμι': [('V-PAI-2S', 'ὀλλυεις')]
        }

        ind = self.makeExceptions(odd_indicatives, ind)
        return ind
    
    def makeImperative(self):

        e = 'ε' if not (self.has_verbal_stem or self.part_pres == 'ἱημι') else ''

        #                    Active                         Middle                             Passive
        p_endings_normal = [[f'{e}', f'{e}τω', f'{e}τε', f'{e}τωσαν'], ['ου', f'{e}σθω', f'{e}σθε', f'{e}σθωσαν'], ['ου', f'{e}σθω', f'{e}σθε', f'{e}σθωσαν']]
        p_endings_full = self.makeContractEndings(p_endings_normal)

        a_endings = [['ον', 'ατω', 'ατε', 'ατωσαν'], ['αι', 'ασθω','ασθε', 'ασθωσαν'], ['ητι', 'ητω', 'ητε', 'ητωσαν']]

        r_endings = [['ε', 'ετω', 'ετε', 'ετωσαν'], ['σο', 'σθω', 'σθε', 'σθωσαν'], ['σο', 'σθω', 'σθε', 'σθωσαν']]

        imperatives = self.makeNonIndicativeForm(p_endings_full, a_endings, r_endings, 'M')

        # Make aorist act. & mid. from present (some will be wrong but get corrected later)
        if self.has_verbal_stem:
            stems = self.verbal_stems[self.part_pres]
            redup_len = len(stems[0]) - len(stems[1])
            for i in range(4): imperatives[i + 4], imperatives[i + 16] = imperatives[i][redup_len:], imperatives[i + 12][redup_len:]

        imp = {}

        voices = ['A', 'M', 'P']
        tenses = ['P', 'A', 'R']
        for i, word in enumerate(imperatives):
            voice = voices[i // 12]
            tense = tenses[(i % 12) // 4]
            number = ['S', 'P'][(i % 4) // 2]
            person = 2 + (i % 2)
            conjugation = f'V-{tense}{voice}M-{person}{number}'

            self.conjugations[conjugation] = imp[conjugation] = word
        
        odd_imperatives = {
            'δυναμαι': [('V-PMM-2S', 'δυνω')],
            'διδωμι': [('V-PAM-2S', 'διδου'), ('V-PMM-2S', 'διδου'), ('V-PPM-2S', 'διδου'), ('V-AAM-2S', 'δος')],
            'τιθημι': [('V-PAM-2S', 'τιθει'), ('V-PMM-2S', 'τιθου'), ('V-PPM-2S', 'τιθου'), ('V-AAM-2S', 'θες')],
            'ἱστημι': [('V-PAM-2S', 'ἱστη'), ('V-PMM-2S', 'ἱστασο'), ('V-PPM-2S', 'ἱστασο'), ('V-AAM-2S', 'στηθι'), ('V-AAM-2P', 'στητω'), ('V-AAM-3S', 'στητε'), ('V-AAM-3P', 'στητωσαν'), ('V-AMM-2S', 'στω')],
            'ἱημι': [('V-PAM-2S', 'ἱη'), ('V-PMM-2S', 'ἱου'), ('V-PPM-2S', 'ἱου'), ('V-AAM-2S', 'ἱες')],
            'φημι': [('V-PAM-2S', 'φη'), ('V-PMM-2S', 'φασο'), ('V-PPM-2S', 'φασο')],
            'πιμπλημι': [('V-PAM-2S', 'πιμπλη'), ('V-PMM-2S', 'πιμπλασο'), ('V-PPM-2S', 'πιμπλασο')]
        }

        imp = self.makeExceptions(odd_imperatives, imp)

        return imp

    def makeInfinitive(self):
        #                   Active    Middle     Passive
        p_endings_normal = [['ειν'], ['εσθαι'],  ['εσθαι']]
        p_endings_full = self.makeContractEndings(p_endings_normal)

        #             Active    Middle     Passive
        a_endings = [['αι'], ['ασθαι'], ['ηναι']]

        r_endings = [['εναι'], ['σθαι'], ['σθαι']]

        infinitives = self.makeNonIndicativeForm(p_endings_full, a_endings, r_endings, 'N')

        inf = {}

        voices = ['A', 'M', 'P']
        tenses = ['P', 'A', 'R']
        for i, word in enumerate(infinitives):
            voice = voices[i // 3]
            tense = tenses[i % 3]
            conjugation = f'V-{tense}{voice}N'

            self.conjugations[conjugation] = inf[conjugation] = word
        
        odd_infinitives = {
            'διδωμι': [('V-PAN', 'διδοναι'), ('V-PMN', 'διδοσθαι'), ('V-PPN', 'διδοσθαι'), ('V-AAN', 'δοναι'), ('V-AMN', 'δοσθαι')],
            'τιθημι': [('V-PAN', 'τιθεναι'), ('V-PMN', 'τιθεσθαι'), ('V-PPN', 'τιθεσθαι'), ('V-AAN', 'θεναι'), ('V-AMN', 'θεσθαι')],
            'ἱστημι': [('V-PAN', 'ἱσταναι'), ('V-PMN', 'ἱστασθαι'), ('V-PPN', 'ἱστασθαι'), ('V-AAN', 'σταναι'), ('V-AMN', 'στασθαι')],
            'ἱημι': [('V-PAN', 'ἱεναι'), ('V-PMN', 'ἱεσθαι'), ('V-AMN', 'ἡσθαι')],
            'πιμπλημι': [('V-PAN', 'πιμπλαναι')],
            'φημι': [('V-PAN', 'φαναι')]
        }

        inf = self.makeExceptions(odd_infinitives, inf)

        return inf

    def makeParticiple(self):
        middle_endings = ['ος', 'ον', 'ου', 'ῳ', 'οι', 'ους', 'ων', 'οις',                   # Masculine
                          'η',  'ην', 'ης', 'ῃ', 'αι', 'ας',  'ων', 'αις',                   # Feminine
                          'ον', 'ον', 'ου', 'ῳ', 'α',  'α',   'ων', 'οις']                   # Neuter

        o = 'ο' if not self.is_other_mi else ''
        ou = 'ου' if not self.is_other_mi else {'διδωμι': 'υ', 'ἱστημι': '', 'τιθημι': 'ι', 'ἱημι': '', 'πιμπλημι': '', 'φημι': ''}[self.part_pres]
        
        p_endings = [['ων',      f'{o}ντα',  f'{o}ντος', f'{o}ντι', f'{o}ντες', f'{o}ντας', f'{o}ντων', f'{ou}σιν',  # Masculine
                      f'{ou}σα', f'{ou}σαν', f'{ou}σης', f'{ou}σῃ', f'{ou}σαι', f'{ou}σας', f'{ou}σων', f'{ou}σαις', # Feminine
                      f'{o}ν',   f'{o}ν',    f'{o}ντος', f'{o}ντι', f'{o}ντα',  f'{o}ντα',  f'{o}ντων', f'{ou}σιν'], # Neuter
                    [f'{o}μεν' + end for end in middle_endings],
                    [f'{o}μεν' + end for end in middle_endings]]

        p_endings_full = self.makeContractEndings(p_endings)

        a = 'α' if not (self.has_verbal_stem or self.part_pres == 'ἱημι') else ''
        a2 = 'α' if not self.has_verbal_stem else {'διδωμι': 'υ', 'ἱστημι': '', 'τιθημι': 'ι'}[self.part_pres]

        a_endings = [['ας',      f'{a}ντα',  f'{a}ντος',  f'{a}ντι',  f'{a}ντες',  f'{a}ντας',  f'{a}ντων',  f'{a2}σιν',     # Masculine
                      f'{a2}σα', f'{a2}σαν', f'{a2}σης',  f'{a2}σῃ',  f'{a2}σαι',  f'{a2}σας',  f'{a2}σων',  f'{a2}σαις',    # Feminine
                      f'{a}ν',   f'{a}ν',    f'{a}ντος',  f'{a}ντι',  f'{a}ντα',   f'{a}ντα',   f'{a}ντων',  f'{a2}σιν'],    # Neuter
                    [f'{a}μεν' + end for end in middle_endings],
                    ['εις', 'εντα', 'εντος', 'εντι', 'εντες', 'εντας', 'εντων', 'εισιν', 'εισα', 'εισαν', 'εισης', 'εισῃ', 'εισαι', 'εισας', 'εισων', 'εισαις', 'εν', 'εν', 'εντος', 'εντι', 'εντα', 'εντα', 'εντων', 'εισιν']]

        r_endings = [['ως', 'οτα', 'οτος', 'οτι', 'οτες', 'οτας', 'οτων', 'οσιν', 'υια', 'υιαν', 'υιας', 'υιᾳ', 'υιαι', 'υιας', 'υιων', 'υιαις', 'ος', 'ος', 'οτος', 'οτι', 'οτα', 'οτα', 'οτων', 'οσιν'],
        ['μεν' + end for end in middle_endings],
        ['μεν' + end for end in middle_endings]]

        participles = self.makeNonIndicativeForm(p_endings_full, a_endings, r_endings, 'P')

        part = {}

        voices = ['A', 'M', 'P']
        tenses = ['P', 'A', 'R']
        decls =  ['N', 'A', 'G', 'D']
        genders = ['M', 'F', 'N']
        for i, word in enumerate(participles):
            voice = voices[i // 72]
            tense = tenses[(i % 72) // 24]   # 2 because there are 2 of P and A each
            number = 'S' if (i % 8 < 4) else 'P'
            decl = decls[i % 4]  # case (but 'case' is a keyword)
            gender = genders[(i % 24) // 8]
            conjugation = f'V-{tense}{voice}P-{decl}{gender}{number}'
            
            self.conjugations[conjugation] = part[conjugation] = word

        odd_participles = {
            'γινωσκω': [('V-AAP-NMS', 'γνους')],
            'διδωμι': [('V-PAP-NMS', 'διδους'), ('V-AAP-NMS', 'δους'), ('V-RAP-NMS', 'δεδους')],
            'τιθημι': [('V-PAP-NMS', 'τιθεις'), ('V-AAP-NMS', 'θεις'), ('V-RAP-NMS', 'τεθεις')],
            'ἱστημι': [('V-PAP-NMS', 'ἱστας'),  ('V-AAP-NMS', 'στας'), ('V-RAP-NMS', 'ἑστας')]
        }

        part = self.makeExceptions(odd_participles, part)

        return part

    def makeSubjunctive(self):
        #                   Active                                         Middle                                               Passive
        p_endings_normal = [['ω', 'ῃς',  'ῃ',  'ωμεν', 'ητε', 'ωσιν'], ['ωμαι', 'ῃ',  'ηται', 'ωμεθα', 'ησθε', 'ωνται'], ['ωμαι', 'ῃ',  'ηται', 'ωμεθα', 'ησθε', 'ωνται']]
        p_endings_e =      [['ω', 'ῃς',  'ῃ',  'ωμεν', 'ητε', 'ωσιν'], ['ωμαι', 'ῃ',  'ηται', 'ωμεθα', 'ησθε', 'ωνται'], ['ωμαι', 'ῃ',  'ηται', 'ωμεθα', 'ησθε', 'ωνται']]
        p_endings_a =      [['ω', 'ᾳς',  'ᾳ',  'ωμεν', 'ατε', 'ωσιν'], ['ωμαι', 'ᾳ',  'αται', 'ωμεθα', 'ασθε', 'ωνται'], ['ωμαι', 'ᾳ',  'αται', 'ωμεθα', 'ασθε', 'ωνται']]
        p_endings_o =      [['ω', 'οις', 'οι', 'ωμεν', 'ωτε', 'ωσιν'], ['ωμαι', 'οι', 'ωται', 'ωμεθα', 'ωσθε', 'ωνται'], ['ωμαι', 'οι', 'ωται', 'ωμεθα', 'ωσθε', 'ωνται']]

        p_endings_full = [p_endings_normal, p_endings_e, p_endings_a, p_endings_o]

        a_endings = [['ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσιν'], ['ωμαι', 'ῃ', 'ηται', 'ωμεθα', 'ησθε', 'ωνται'], ['ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσιν']]

        subjunctives = self.makeNonIndicativeForm(p_endings_full, a_endings, [], 'S')

        # Make aorist act. & mid. from present (some will be wrong but get corrected later)
        if self.has_verbal_stem:
            stems = self.verbal_stems[self.part_pres]
            redup_len = len(stems[0]) - len(stems[1])
            for i in range(6): subjunctives[i + 6], subjunctives[i + 18] = subjunctives[i][redup_len:], subjunctives[i + 12][redup_len:]
        
        if self.part_pres == 'διδωμι': subjunctives = [w.replace('η','ω').replace('ῃ','ῳ') for w in subjunctives]

        sub = {}

        voices = ['A', 'M', 'P']
        for i, word in enumerate(subjunctives):
            voice = voices[i // 12]
            tense = ['P', 'A'][(i % 12) // 6]   # 2 because there are 2 of P and A each
            number = 'S' if (i % 6 < 3) else 'P'
            person = (i % 3) + 1
            conjugation = f'V-{tense}{voice}S-{person}{number}'

            self.conjugations[conjugation] = sub[conjugation] = word
        
        odd_subjunctives = {'ἱημι': [('V-AMS-1S', 'ὡμαι'), ('V-AMS-2S', 'ἡς'), ('V-AMS-3S', 'ἡται'), ('V-AMS-1P', 'ὡμεθα'), ('V-AMS-2P', 'ἡσθε'), ('V-AMS-3P', 'ὡνται')]}

        sub = self.makeExceptions(odd_subjunctives, sub)

        return sub

    def makeNonIndicativeForm(self, p_endings_full, a_endings_full, r_endings_full, mood):
        num_forms = sum([len(ls) for ls in a_endings_full])
        
        present = ['' for _ in range(num_forms)]
        aorist = ['' for _ in range(num_forms)]
        if mood != 'S': perfect = ['' for _ in range(num_forms)]

        # Present
        if self.stem_pres != None:
            present = []
            is_middle_only = self.stem_pres['is_middle_only']
            is_perfect_only = self.stem_pres['is_perfect_only']
            voices = [1] if is_middle_only else [0] if self.word == 'οἰδα' else [0, 1, 2]

            # Get stem
            stem = self.stem_pres['base_stem']
            contract_letter = self.getContractLetter(stem)
            ending_val = ['', 'ε', 'α', 'ο'].index(contract_letter) if (not self.is_other_mi or mood != 'S') else 0 # used to determine what kind of endings to attach to the word
            stem = stem if ending_val == 0 or is_perfect_only else stem[:-1]
            if (is_perfect_only or self.is_other_mi) and mood == 'S': stem = stem[:-1]    # extending the line above (would be ugly to do it all in one line) 

            for v in voices:
                p_endings = p_endings_full[ending_val][v] if not (is_perfect_only and mood != 'S') else r_endings_full[v]
                present += [stem + end for end in p_endings]
            
            present = self.padConjugations(voices, present, num_forms)
        
        # Aorist
        if self.stem_aor_act != None or self.stem_aor_pas != None:
            aorist = []
            is_middle_only = False if self.stem_aor_act == None else self.stem_aor_act['is_middle_only']
            voices = [1] if is_middle_only else [2] if self.stem_aor_act == None else [0, 1] if self.stem_aor_pas == None else [0, 1, 2]
            is_odd_aorist_ending = self.part_pres in ['βαινω', 'γινωσκω']

            for v in voices:
                stem = self.stem_aor_act['base_stem'] if v != 2 else self.stem_aor_pas['base_stem']
                if (self.part_pres == 'ἱημι' and mood == 'P' and v == 1): stem = 'ἡ' 

                ending_val = 1 if self.isLiquid(stem) else 0
                is_second_aorist = False if v == 2 else self.stem_aor_act['is_second_aorist']

                a_endings = p_endings_full[ending_val][v] if is_second_aorist else a_endings_full[v]
                aorist += [stem + end for end in a_endings] if (not is_odd_aorist_ending or v == 2) else self.oddAoristEndings(stem[:-1], v, mood, a_endings)
            
            aorist = self.padConjugations(voices, aorist, num_forms)
        
        # Perfect
        if mood != 'S' and (self.stem_perf_act != None or self.stem_perf_pas != None):
            perfect = []
            is_middle_only = False if self.stem_perf_act == None else self.stem_perf_act['is_middle_only']
            voices = [1] if is_middle_only else [1, 2] if self.stem_perf_act == None else [0] if self.stem_perf_pas == None else [0, 1, 2]

            for v in voices:
                # Get stem
                stem = self.stem_perf_act['stem'] if v == 0 or is_middle_only else self.stem_perf_pas['stem']
                stem_end = stem[-1]
                r_endings = r_endings_full[v]
                if v == 0 or stem_end not in ['π', 'κ', 'σ', 'ν']:
                    perfect += [stem + end for end in r_endings]
                    continue
                
                # Stems for middle/passive ending in a consonant
                for end in r_endings:
                    start_letter = 'σθ' if end.startswith('σθ') else end[0]
                    replacements = self.perfect_replacements[start_letter]
                    resolved_cluster = replacements[stem_end]
                    if resolved_cluster == 'periphrastic': new_ending = 'σμενος εἰ' # periphrastic
                    else: new_ending = resolved_cluster + end[len(start_letter):]
                    perfect += [stem[:-1] + new_ending]

            perfect = self.padConjugations(voices, perfect, num_forms)

        forms = []
        moods = [present, aorist, perfect] if mood != 'S' else [present, aorist]
        n = int(num_forms / 3)
        for i in range(3):
            for m in moods:
                forms += m[(n*i):(n*(i + 1))]
        
        return forms

    def makeIndicativeForm(self, p_endings_full, i_endings_full, a_endings_full, r_endings_full, l_endings_full):
        # For each tense you need to:
            # Acquire the relevant stem
            # Set all its forms to '' if None
            # Check its voices and set all its invalid voices to ''
            # Conjugate all valid voices
        # Encode what each tense and voice uses as its stem

        num_forms = 18 # 6 conjugations for each of 3 voices
        
        present = ['' for _ in range(num_forms)]
        imperfect = ['' for _ in range(num_forms)]
        future = ['' for _ in range(num_forms)]
        aorist = ['' for _ in range(num_forms)]
        perfect = ['' for _ in range(num_forms)]
        pluperfect = ['' for _ in range(num_forms)]

        # Present & Imperfect
        if self.stem_pres != None:
            present = []
            imperfect = []
            is_middle_only = self.stem_pres['is_middle_only']
            is_perfect_only = self.stem_pres['is_perfect_only']
            voices = [1] if is_middle_only else [0] if self.word == 'οἰδα' else [0, 1, 2]

            # Get stem
            stem = self.stem_pres['stem']
            contract_letter = self.getContractLetter(stem)
            ending_val = ['', 'ε', 'α', 'ο'].index(contract_letter) if not self.is_other_mi else 0 # used to determine what kind of endings to attach to the word
            stem = stem if (ending_val == 0 or is_perfect_only) else stem[:-1]
            stem_aug = self.addAugment(stem)
            stem_long_final_letter = stem[:-1] + self.lengthenLetter(stem[-1])

            for v in voices:
                p_endings = p_endings_full[ending_val][v] if not is_perfect_only else r_endings_full[v]
                present += [stem + end for end in p_endings] if (not self.is_other_mi or v != 0) else [stem_long_final_letter + end for end in p_endings[:3]] + [stem + end for end in p_endings[3:]]
                
                i_endings = i_endings_full[ending_val][v] if not is_perfect_only else l_endings_full[v]
                imperfect += [stem_aug + end for end in i_endings]
            
            present = self.padConjugations(voices, present, 18)
            imperfect = self.padConjugations(voices, imperfect, 18)

        # Future
        if self.stem_fut != None or self.stem_aor_pas != None:
            future = []
            is_middle_only = False if self.stem_fut == None else self.stem_fut['is_middle_only']
            voices = [1] if is_middle_only else [2] if self.stem_fut == None else [0, 1] if self.stem_aor_pas == None else [0, 1, 2]

            for v in voices:
                # Get stem
                stem = self.stem_fut['stem'] if v != 2 else self.stem_aor_pas['base_stem']
                contract_letter = self.getContractLetter(stem)
                ending_val = ['', 'ε', 'α', 'ο'].index(contract_letter) # used to determine what kind of endings to attach to the word
                stem = stem if ending_val == 0 else stem[:-1]

                if self.isLiquid(stem): ending_val = 1

                f_endings = p_endings_full[ending_val][v]
                connector = '' if v != 2 else 'ησ'
                future += [stem + connector + end for end in f_endings]
            
            future = self.padConjugations(voices, future, 18)

        # Aorist
        if self.stem_aor_act != None or self.stem_aor_pas != None:
            aorist = []
            is_middle_only = False if self.stem_aor_act == None else self.stem_aor_act['is_middle_only']
            voices = [1] if is_middle_only else [2] if self.stem_aor_act == None else [0, 1] if self.stem_aor_pas == None else [0, 1, 2]
            is_odd_aorist_ending = self.part_pres in ['βαινω', 'γινωσκω']

            for v in voices:
                # Get stem
                stem = self.stem_aor_act['stem'] if v != 2 else self.stem_aor_pas['stem']

                ending_val = 1 if self.isLiquid(stem) else 0
                is_second_aorist = False if v == 2 else self.stem_aor_act['is_second_aorist']

                if is_odd_aorist_ending: stem = stem[:-1]   # remove strong vowel from end of stem

                a_endings = i_endings_full[ending_val][v] if is_second_aorist else a_endings_full[v]

                if (v == 1 and self.has_verbal_stem): aorist += ['ἐ' + elem[(1 if self.part_pres == 'ἱστημι' else 3):] for elem in imperfect[6:12]]
                elif (self.part_pres == 'ἱημι'): aorist += ['ἡ' + elem[2:] for elem in imperfect[6:12]]
                elif (is_odd_aorist_ending and v != 2): aorist += self.oddAoristEndings(stem, v, 'I', [])
                else: aorist += [stem + end for end in a_endings]
            
            aorist = self.padConjugations(voices, aorist, 18)

        # Perfect & Pluperfect
        if self.stem_perf_act != None or self.stem_perf_pas != None:
            perfect = []
            pluperfect = []
            is_middle_only = False if self.stem_perf_act == None else self.stem_perf_act['is_middle_only']
            voices = [1] if is_middle_only else [1, 2] if self.stem_perf_act == None else [0] if self.stem_perf_pas == None else [0, 1, 2]

            for v in voices:
                # Get stem
                stem = self.stem_perf_act['stem'] if v == 0 or is_middle_only else self.stem_perf_pas['stem']
                stem_aug = self.addAugment(stem)
                stem_end = stem[-1]
                r_endings = r_endings_full[v]
                l_endings = l_endings_full[v]
                if v == 0 or stem_end not in ['π', 'κ', 'σ', 'ν']:
                    perfect += [stem + end for end in r_endings]
                    pluperfect += [stem_aug + end for end in l_endings]
                    continue
                
                # Stems for middle/passive ending in a consonant
                r_endings[5] = l_endings[5] = 'μενοι εἰσιν'    # periphrastic
                for i, end in enumerate(r_endings + l_endings):
                    start_letter = 'σθ' if end.startswith('σθ') else end[0]
                    replacements = self.perfect_replacements[start_letter]
                    resolved_cluster = replacements[stem_end]
                    new_ending = resolved_cluster + end[len(start_letter):] if (resolved_cluster != 'periphrastic') else 'σμενος εἰ' # periphrastic
                    if i < 6: perfect += [stem[:-1] + new_ending]
                    else:  pluperfect += [stem_aug[:-1] + new_ending]

            perfect = self.padConjugations(voices, perfect, 18)
            pluperfect = self.padConjugations(voices, pluperfect, 18)

        indicatives = []
        moods = [present, future, imperfect, aorist, perfect, pluperfect]
        for i in range(3):
            for m in moods:
                indicatives += m[(6*i):(6*(i + 1))]
        
        return indicatives

    def makeExceptions(self, exceptions: dict, form: list):
        if self.part_pres not in exceptions.keys(): return form
        info = exceptions[self.part_pres]
        for tup in info: self.conjugations[tup[0]] = form[tup[0]] = tup[1]
        return form


class Noun:

    def __init__(self, word, definition, article, genitive, dxp):
        self.word = word
        self.definition = definition
        self.article = article
        self.genitive = genitive
        self.dxp = dxp

        self.gender = self.getGender()

        irregular_singular = self.isIrregular()
        if irregular_singular:
            self.declensions = irregular_singular
            return

        self.category = self.getCategory()
        self.root_word = self.getRootWord()

        self.declensions = self.getDeclensions()

    def getGender(self):
        genders = {
            'ὁ' : 'm',
            'ἡ' : 'f',
            'το' : 'n'
        }
        
        if self.article not in genders.keys(): raise ValueError(f'Illegal article {self.article} for {self.word}') 
        
        return genders[self.article]

    def getCategory(self):
        if str(self.genitive) == 'nan': return 0

        ### 2nd Declension
        if self.gender in ['m', 'f'] and self.word[-2:] == 'ος' and self.genitive == '-ου': return 1
        if self.gender == 'n' and self.word[-2:] == 'ον' and self.genitive == '-ου': return 2

        ### 1st Declension
        if self.gender == 'f' and self.word[-1] == 'η' and self.genitive == '-ης': return 3
        if self.gender == 'f' and self.word[-1] == 'α' and self.genitive == '-ας': return 4
        if self.gender == 'f' and self.word[-1] == 'α' and self.genitive == '-ης': return 5
        if self.gender == 'm' and self.word[-2:] == 'ης' and self.genitive == '-ου': return 6
        if self.gender == 'm' and self.word[-2:] == 'ας' and self.genitive == '-ου': return 7
        if self.word[-2:] == 'ας' and self.genitive == '-α': return 8   # names

        ### 3rd Declension
        if self.genitive == '-ους': return 9
        if self.genitive == '-εως' and self.gender == 'm': return 10
        if self.genitive == '-εως' and self.gender == 'f': return 11
        if self.genitive == '-υος': return 12   # e.g. ιχθυς
        if '-' not in self.genitive and self.gender in ['m', 'f']: return 13
        if '-' not in self.genitive and self.gender == 'n': return 14

        raise ValueError(f'Noun \'{self.word}\' does not fit any currently defined category. Please investigate further.')

    def getRootWord(self):
        if self.category in [1, 2, 6, 7, 8, 9, 10, 11, 12]: return self.word[:-2]
        if self.category in [3, 4, 5]: return self.word[:-1]
        if self.category in [0]: return self.word
        if self.category in [13, 14]: return self.genitive[:-2]
        raise ValueError(f'Noun \'{self.word}\' has no currently defined root word. Please investigate further.')
    
    def isIrregular(self):
        "Assumes no plural exists and returns the defined endings"

        words = ['Ἰησους', 'Μωϋσης', 'νους', 'πατηρ', 'μητηρ', 'θυγατηρ']
        if self.word not in words: return False

        # False = singular only, True = singular and plural
        roots = {
            'Ἰησους': ['Ἰησου', False],
            'Μωϋσης': ['Μωϋσ', False],
            'νους': ['νο', False],
            'πατηρ': ['πατρ', True],
            'μητηρ': ['μητρ', True],
            'θυγατηρ': ['θυγατρ', True]
        }

        root = roots[self.word][0]
        has_plural = roots[self.word][1]

        g = self.gender.upper()
        titles = [f'N-N{g}S', f'N-A{g}S', f'N-G{g}S', f'N-D{g}S', f'N-V{g}S',
                  f'N-N{g}P', f'N-A{g}P', f'N-G{g}P', f'N-D{g}P', f'N-V{g}P']

        family_words = ['πατηρ', 'μητηρ', 'θυγατηρ']    # These words have a slightly inconsistent root

        if self.word == 'Ἰησους': d = ['ς', 'ν', '', '', 'ς']
        elif self.word == 'Μωϋσης': d = ['ης', 'ην', 'εως', 'ει', 'ης']
        elif self.word == 'νους': d = ['υς', 'υν', 'ος', 'ι', 'υς']
        elif self.word in family_words: d = ['', 'α', 'ος', 'ι', '', 'ες', 'ας', 'ων', 'ασιν', 'ες']

        declined_words = {}

        for i, t in enumerate(titles):
            if self.word in family_words and i in [1, 5, 6, 7, 9]: root = roots[self.word][0][:-1] + 'ε' + roots[self.word][0][-1:]
            else: root = roots[self.word][0]

            if i == 0: declined_words[t] = self.word
            elif (i in [4, 9]) and self.word != 'πατηρ': declined_words[t] = declined_words[titles[i - 4]]  # Voc. is normally the same as Nom.
            elif i >= 5 and not has_plural: declined_words[t] = ''
            else: declined_words[t] = root + d[i]

            if self.word == 'πατηρ' and i == 4: declined_words[t] = 'πατερ'

        return declined_words

    def getDeclensionEndings(self):
        declensions = {
            0:  ['', '', '', '', '', '', '', '', '', ''],
            1:  ['ος', 'ον', 'ου',  'ῳ',  'ε',  'οι',  'ους', 'ων',  'οις',  'οι'],
            2:  ['ον', 'ον', 'ου',  'ῳ',  'ον', 'α',   'α',   'ων',  'οις',  'α'],
            3:  ['η',  'ην', 'ης',  'ῃ',  'η',  'αι',  'ας',  'ων',  'αις',  'αι'],
            4:  ['α',  'αν', 'ας',  'ᾳ',  'α',  'αι',  'ας',  'ων',  'αις',  'αι'],
            5:  ['α',  'αν', 'ης',  'ῃ',  'α',  'αι',  'ας',  'ων',  'αις',  'αι'],
            6:  ['ης', 'ην', 'ου',  'ῃ',  'ης', 'αι',  'ας',  'ων',  'αις',  'αι'],
            7:  ['ας', 'αν', 'ου',  'ᾳ',  'ας', 'αι',  'ας',  'ων',  'αις',  'αι'],
            8:  ['ας', 'αν', 'α',   'ᾳ',  'ας', 'ας',  'αν',  'α',   'ᾳ',    'ας'],
            9:  ['ος', 'ος', 'ους', 'ει', 'ος', 'η',   'η',   'ων',  'εσιν', 'η'],
            10: ['υς', 'α',  'ως',  'ι',  'υς', 'ις',  'ις',  'ων',  'υσιν', 'ις'],
            11: ['ις', 'ιν', 'εως', 'ει', 'ις', 'εις', 'εις', 'εων', 'εσιν', 'εις'],
            12: ['ς',  'ν',  'ος',  'ι',  'ς',  'ες',  'ας',  'ων',  'σιν',  'ες'],
            13: ['ς',  'α',  'ος',  'ι',  'ς',  'ες',  'ας',  'ων',  'σιν',  'ες'],
            14: ['',   '',   'ος',  'ι',  '',   'α',   'α',   'ων',  'σιν',  'α']
        }

        return declensions[self.category]

    def getDeclensions(self):
        # TODO Add all of 3rd declension

        irregular = self.isIrregular()
        if irregular != False: return irregular

        d = self.getDeclensionEndings()

        g = self.gender.upper()

        titles = [f'N-N{g}S', f'N-A{g}S', f'N-G{g}S', f'N-D{g}S', f'N-V{g}S',
                  f'N-N{g}P', f'N-A{g}P', f'N-G{g}P', f'N-D{g}P', f'N-V{g}P']

        declined_words = {}

        is_name = self.word[0].lower() != self.word[0]

        for i, t in enumerate(titles):
            if i == 0: declined_words[t] = self.word    # word is always the Nom. Sing. so just do this
            elif is_name and i >= 5: declined_words[t] = ''  # If it's a name don't do plurals
            elif i == 8 and isinstance(self.dxp, str): declined_words[t] = self.dxp
            elif (i % 5 == 4) and (self.category != 1): declined_words[t] = declined_words[titles[i - 4]]  # Voc. is normally the same as Nom.
            elif (i % 5 == 1) and (self.gender == 'n'): declined_words[t] = declined_words[titles[i - 1]]  # Neuter Acc. = Neuter Nom.
            else: declined_words[t] = self.root_word + d[i]

            declined_words[t] = self.resolveSigmaClusters(declined_words[t])    # Resolve any clusters created from adding a sigma (3rd declension)

        return declined_words

    def resolveSigmaClusters(self, word: str):
        replacements = {
            'πσ': 'ψ',
            'φσ': 'ψ',
            'βσ': 'ψ',
            'σψ': 'ψ',
            'ζσ': 'σ',
            'τσ': 'σ',
            'δσ': 'σ',
            'θσ': 'σ',
            'νσ': 'σ',
            'σσσ': 'ξ',
            'σξ': 'ξ',
            'κσ': 'ξ',
            'χσ': 'ξ',
            'γσ': 'ξ'
        }

        for key, val in replacements.items():
            word = word.replace(key, val)
        
        return word


class Adjective:

    def __init__(self, nms, definition, nns, gms, nfs):
        self.nms = nms
        self.definition = definition
        self.nns = nns
        self.gms = gms
        self.nfs = nfs

        self.is_3rd_declension = '-' not in self.nns

        self.root_word = self.getRootWord()
        self.declensions = {}
        self.getDeclensions()

    def getMasculineEndings(self):
        if not self.is_3rd_declension:  return ['ος', 'ον', 'ου', 'ῳ', 'ε', 'οι', 'ους', 'ων', 'οις', 'οι']
        
        if self.gms[-2:] == 'ος': return ['', 'α', 'ος', 'ι', '', 'ες', 'ας', 'ων', 'σιν', 'ες']
        if self.gms[-3:] == 'ους': return ['ης', 'η', 'ους', 'ει', 'ης', 'εις', 'εις', 'ων', 'εσιν', 'εις']
        return ['' for _ in range(10)]
        
    def getFeminineEndings(self):
        if not self.is_3rd_declension:
            if self.nfs == '-η': return ['η', 'ην', 'ης', 'ῃ', 'η', 'αι', 'ας', 'ων', 'αις', 'αι']
            return ['α', 'αν', 'ας', 'ᾳ', 'α', 'αι', 'ας', 'ων', 'αις', 'αι']
        
        return self.getMasculineEndings()
          
    def getNeuterEndings(self):
        if not self.is_3rd_declension:
            if self.nns == '-ο': return ['ο', 'ο', 'ου', 'ῳ', 'ον', 'α', 'α', 'ων', 'οις', 'α']
            return ['ον', 'ον', 'ου', 'ῳ', 'ον', 'α', 'α', 'ων', 'οις', 'α']
        
        if self.gms[-2:] == 'ος': return ['', '', 'ος', 'ι', '', 'α', 'α', 'ων', 'σιν', 'α']
        if self.gms[-3:] == 'ους': return ['ες', 'ες', 'ους', 'ει', 'ες', 'η', 'η', 'ων', 'εσιν', 'η']
        return ['' for _ in range(10)]
        
    def getRootWord(self):
        if self.nms == 'μεγας': return 'μεγαλ'
        if self.nms == 'πολυς': return 'πολλ'

        if not self.is_3rd_declension: return self.nms[:-2]

        if self.gms[-2:] == 'ος': return self.gms[:-2]
        if self.gms[-3:] == 'ους': return self.gms[:-3]
        return ''

    def isIrregular(self):
        self.isNumber()
        self.isMegas()
        self.isPolys()
        self.isAionios()
        self.isOutos()
        self.isPas()
        self.isEis()
        self.isKreitton()

    def isPas(self):
        if self.nms not in ['πας', 'ἁπας']: return
        
        fems = ['πασα', 'πασαν', 'πασης', 'πασῃ', 'πασα', 'πασαι', 'πασας', 'πασων', 'πασαις', 'πασαι']

        start_a = '' if self.nms == 'πας' else 'ἁ'

        for i, key in enumerate(list(self.declensions.keys())[10:20]):
            self.declensions[key] = start_a + fems[i]
    
    def isEis(self):
        if self.nms not in ['εἱς', 'οὐδεις', 'μηδεις']: return False

        forms = ['εἱς', 'ἑνα', 'ἑνος', 'ἑνι', 'εἱς', '', '', '', '', '',
        'μια', 'μιαν', 'μιας', 'μιᾳ', 'μια', '', '', '', '', '',
        'ἑν', 'ἑν', 'ἑνος', 'ἑνι', 'ἑν', '', '', '', '', '']

        prefixes = {'εἱς': '', 'οὐδεις': 'οὐδ', 'μηδεις': 'μηδ'}
        prefix = prefixes[self.nms]

        genders = ['M', 'F', 'N']
        cases = ['N', 'A', 'G', 'D', 'V']
        numbers = ['S', 'P']
        i = 0  # to make the code below prettier
        for g in genders:
            for n in numbers:
                for c in cases:
                    word_form = prefix + forms[i]
                    word_form = word_form.replace('δμ', 'δεμ')
                    if i % 10 >= 5: word_form = ''
                    self.declensions[f'Adj-{c}{g}{n}'] = word_form
                    i += 1
        return True

    def isOutos(self):
        if self.nms != 'οὑτος': return
        dk = list(self.declensions.keys())
        for k in dk[1:5] + dk[6:10] + dk[20:]: self.declensions[k] = 'του' + self.declensions[k][2:]
        for k in ['Adj-NFS', 'Adj-NFP']: self.declensions[k] = 'αὑ' + self.declensions[k][2:]
        for k in dk[11:15] + dk[16:20]: self.declensions[k] = 'ταυ' + self.declensions[k][2:]

    def isAionios(self):
        if self.nms != 'αἰωνιος': return
        feminine = ['Adj-NFS', 'Adj-AFS', 'Adj-GFS', 'Adj-DFS', 'Adj-VFS', 'Adj-NFP', 'Adj-AFP', 'Adj-GFP', 'Adj-DFP', 'Adj-VFP']
        for f in feminine:
            m = f.replace('F', 'M')
            self.declensions[f] = self.declensions[m]
    
    def isMegas(self):
        if self.nms != 'μεγας': return
        self.declensions['Adj-NMS'] = 'μεγας'
        self.declensions['Adj-AMS'] = 'μεγαν'
        self.declensions['Adj-NNS'] = 'μεγα'
        self.declensions['Adj-ANS'] = 'μεγα'

    def isPolys(self):
        if self.nms != 'πολυς': return
        self.declensions['Adj-NMS'] = 'πολυς'
        self.declensions['Adj-AMS'] = 'πολυν'
        self.declensions['Adj-NNS'] = 'πολυ'
        self.declensions['Adj-ANS'] = 'πολυ'

    def isKreitton(self):
        if self.nms != 'κρειττων': return
        for key in list(self.declensions.keys())[20:]: self.declensions[key] = self.declensions[key].replace('ττ', 'σσ')

    def isNumber(self):
        if self.nns not in ['-', 'δυο', 'τρια', 'τεσσαρα']: return False

        if self.nns == '-':
            for key in self.declensions.keys(): self.declensions[key] = self.nms if key[-1] == 'P' else ''
            return True
        
        info = {
            'δυο': ['δυο', 'δυο', 'δυο', 'δυσιν', 'δυο', 'δυο', 'δυο', 'δυο', 'δυσιν', 'δυο', 'δυο', 'δυο', 'δυο', 'δυσιν', 'δυο'],
            'τρεις': ['τρεις', 'τρεις', 'τριων', 'τρισιν', 'τρεις', 'τρεις', 'τρεις', 'τριων', 'τρισιν', 'τρεις', 'τρια', 'τρια', 'τριων', 'τρισιν', 'τρια'],
            'τεσσαρες': ['τεσσαρες', 'τεσσαρας', 'τεσσαρων', 'τεσσαρσιν', 'τεσσαρες', 'τεσσαρες', 'τεσσαρας', 'τεσσαρων', 'τεσσαρσιν', 'τεσσαρες', 'τεσσαρα', 'τεσσαρα', 'τεσσαρων', 'τεσσαρσιν', 'τεσσαρα']
        }

        for i, key in enumerate(self.declensions.keys()):
            self.declensions[key] = info[self.nms][i - 5 - 5 * ((i - 5) // 10)] if key[-1] == 'P' else ''
        return True

    def getDeclensions(self):
        endings = self.getMasculineEndings() + self.getFeminineEndings() + self.getNeuterEndings()

        titles = ['Adj-NMS', 'Adj-AMS', 'Adj-GMS', 'Adj-DMS', 'Adj-VMS', 'Adj-NMP', 'Adj-AMP', 'Adj-GMP', 'Adj-DMP', 'Adj-VMP',
                  'Adj-NFS', 'Adj-AFS', 'Adj-GFS', 'Adj-DFS', 'Adj-VFS', 'Adj-NFP', 'Adj-AFP', 'Adj-GFP', 'Adj-DFP', 'Adj-VFP',
                  'Adj-NNS', 'Adj-ANS', 'Adj-GNS', 'Adj-DNS', 'Adj-VNS', 'Adj-NNP', 'Adj-ANP', 'Adj-GNP', 'Adj-DNP', 'Adj-VNP']

        for i, t in enumerate(titles):
            if i == 0: self.declensions[t] = self.nms
            elif self.is_3rd_declension and i in [20, 21]: self.declensions[t] = self.nns
            elif i % 5 == 4: self.declensions[t] = self.declensions[titles[i - 4]]   # Voc. same as Nom.
            else: self.declensions[t] = self.root_word + endings[i]

        self.isIrregular()  # deal with irregular adjectives

    def resolveSigmaClusters(self, word: str):
        replacements = {
            'πσ': 'ψ',
            'φσ': 'ψ',
            'βσ': 'ψ',
            'σψ': 'ψ',
            'ζσ': 'σ',
            'τσ': 'σ',
            'δσ': 'σ',
            'θσ': 'σ',
            'νσ': 'σ',
            'σσσ': 'ξ',
            'σξ': 'ξ',
            'κσ': 'ξ',
            'χσ': 'ξ',
            'γσ': 'ξ',
            'οντσ': 'ουσ',
            'εντσ': 'εισ'
        }

        for key, val in replacements.items():
            word = word.replace(key, val)
        
        return word


if __name__ == '__main__':
    os.system('cls')

