"""Turn Devanagari speech-to-text into Roman Hinglish, the way Aisha's lines are written
("मेरा इंटरनेट नहीं चल रहा है" -> "mera internet nahin chal raha hai"). Rule-based, no downloads."""
import re, unicodedata

VOW = {'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ee', 'उ': 'u', 'ऊ': 'oo', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au', 'ऋ': 'ri', 'ऑ': 'o', 'ऍ': 'e'}
MAT = {'ा': 'a', 'ि': 'i', 'ी': 'i', 'ु': 'u', 'ू': 'u', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ृ': 'ri', 'ॉ': 'o', 'ॅ': 'e'}
CON = {'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'n', 'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'n',
       'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n', 'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
       'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm', 'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 'sh',
       'ष': 'sh', 'स': 's', 'ह': 'h', 'क़': 'q', 'ख़': 'kh', 'ग़': 'g', 'ज़': 'z', 'फ़': 'f', 'ड़': 'r', 'ढ़': 'rh'}
NUKTA, VIRAMA = '़', '्'
NASAL = {'ं': 'n', 'ँ': 'n', 'ः': 'h'}
DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')

def word(w):
    # split into syllables: (consonant or vowel, vowel sound, explicit?)
    syl, i = [], 0
    while i < len(w):
        ch = w[i]
        if i + 1 < len(w) and w[i + 1] == NUKTA:
            ch, i = ch + NUKTA, i + 1
        if ch in CON:
            if i + 1 < len(w) and w[i + 1] == VIRAMA:
                syl.append([CON[ch], '', True]); i += 2; continue
            if i + 1 < len(w) and w[i + 1] in MAT:
                syl.append([CON[ch], MAT[w[i + 1]], True]); i += 2; continue
            syl.append([CON[ch], 'a', False]); i += 1; continue
        if ch in VOW:
            syl.append(['', VOW[ch], True]); i += 1; continue
        if ch in NASAL and syl:
            syl[-1][1] += NASAL[ch]; syl[-1][2] = True; i += 1; continue
        syl.append([ch, '', True]); i += 1
    # schwa deletion: final inherent 'a', and a medial one between a vowel and an explicit vowel
    if len(syl) > 1 and not syl[-1][2] and syl[-1][1] == 'a':
        syl[-1][1] = ''
    for k in range(1, len(syl) - 1):
        if not syl[k][2] and syl[k][1] == 'a' and syl[k - 1][1] and syl[k + 1][0] and syl[k + 1][2] and syl[k + 1][1]:
            syl[k][1] = ''
    return ''.join(c + v for c, v, _ in syl)

FIX = {'इंटरनेट': 'internet', 'मोबाइल': 'mobile', 'नंबर': 'number', 'कॉल': 'call', 'फाइव': 'five', 'हाय': 'hi',
       'हां': 'haan', 'हाँ': 'haan', 'ठीक': 'theek', 'पैक': 'pack', 'कोड': 'code', 'फाइबर': 'fiber', 'ओके': 'okay',
       'नहीं': 'nahi', 'आयशा': 'Aisha', 'वाईफाई': 'wifi', 'वाई-फाई': 'wifi', 'राउटर': 'router', 'डाटा': 'data', 'डेटा': 'data',
       'टिकट': 'ticket', 'केबल': 'cable', 'ग्रीन': 'green', 'प्लान': 'plan', 'रिचार्ज': 'recharge', 'एयरटेल': 'Airtel',
       'थैंक': 'thank', 'यू': 'you', 'सॉरी': 'sorry', 'प्लीज': 'please', 'प्लीज़': 'please', 'हेलो': 'hello', 'हैलो': 'hello',
       'जीरो': 'zero', 'वन': 'one', 'टू': 'two', 'थ्री': 'three', 'फोर': 'four', 'सिक्स': 'six', 'सेवन': 'seven',
       'एट': 'eight', 'नाइन': 'nine', 'ट्रिपल': 'triple', 'डबल': 'double', 'एक्सस्ट्रीम': 'Xstream', 'इंग्लिश': 'English', 'हिंदी': 'Hindi'}

def roman(text):
    text = unicodedata.normalize('NFD', text).translate(DIGITS).replace('।', '.')
    return re.sub(r'[\u0900-\u097F]+', lambda m: FIX.get(m.group(0)) or word(m.group(0)), text)

if __name__ == '__main__':
    for t in ['हाय आयशा।', 'मेरा इंटरनेट नहीं चल रहा है।', 'मैंने अभी-अभी आपको पूरा मोबाइल नंबर दिया है मेरा।', 'हां जी।', 'ठीक है।', 'कुछ भी नहीं पता पड़ रहा है।', 'नहीं चल रहा, इसलिए तो कॉल किया है मैंने आपको।', 'एटी फाइव। तो।', 'पिन कोड।', '3 जी पैक है।']:
        print(roman(t))
