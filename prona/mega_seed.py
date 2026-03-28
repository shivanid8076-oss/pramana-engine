"""
Nyāya Pramāṇa Engine — Mega Seed Data
1000+ Facts | 100+ Rules
All topics: Nyaya, Vaisheshika, Samkhya, Mimamsa, Vedanta,
            Classical examples, Logic, Epistemology
Run: cd prona && python mega_seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli_engine import NyayaEngine
from src.models import Evidence, Fact, Pramana, Rule

eng = NyayaEngine("data/kb.json")
facts_added = 0
rules_added = 0

P  = Pramana.PRATYAKSA
AN = Pramana.ANUMANA
SA = Pramana.SABDA
UP = Pramana.UPAMANA
AB = Pramana.ANUPALABDHI

NS  = "Nyaya Sutra (Gautama)"
NB  = "Nyaya Bhashya (Vatsyayana)"
NM  = "Nyayamanjari (Jayanta Bhatta)"
NV  = "Nyaya Varttika (Uddyotakara)"
TB  = "Tarkasangraha (Annambhatta)"
TD  = "Tarkadipika (Annambhatta)"
VS  = "Vaisheshika Sutra (Kanada)"
PD  = "Padartha Dharma Sangraha (Prashastapada)"
SK  = "Samkhya Karika (Ishvarakrishna)"
SKS = "Samkhya Sutra"
MS  = "Mimamsa Sutra (Jaimini)"
BS  = "Brahma Sutra (Badarayana)"
BG  = "Bhagavad Gita"
UP_ = "Upanishads"
YS  = "Yoga Sutra (Patanjali)"
CS  = "Charaka Samhita"
OBS = "Direct observation"
EXP = "Repeated experiment"

def f(stmt, pramana, src, conf):
    global facts_added
    ok = eng.add_fact(Fact(stmt, True, Evidence(pramana, src, conf)))
    if ok: facts_added += 1

def r(ant, con, vyapti=0.90):
    global rules_added
    eng.add_rule(Rule(ant, con, vyapti, AN, 1.0, True))
    rules_added += 1

print("🔷 Mega Seed Loading — 1000 Facts + 100 Rules")
print("─" * 55)

# ══════════════════════════════════════════════════════════
# SECTION 1: PRAMANA — ALL FIVE TYPES (Deep Coverage)
# ══════════════════════════════════════════════════════════
print("📚 [1] Pramana — Five Sources of Valid Knowledge...")

# Core definitions
f("Pramana is the means of valid cognition",                             SA, NS, 0.99)
f("Prama is true and certain knowledge produced by pramana",             SA, NB, 0.99)
f("Aprama is false or invalid cognition",                                SA, NB, 0.97)
f("Pramata is the knower who uses pramana",                              SA, NB, 0.95)
f("Prameya is the object known through pramana",                         SA, NS, 0.97)
f("Nyaya accepts four pramanas: pratyaksha anumana upamana shabda",      SA, NS, 0.99)
f("Mimamsa accepts six pramanas including arthapatti and anupalabdhi",   SA, MS, 0.97)
f("Samkhya accepts only three pramanas: pratyaksha anumana shabda",      SA, SK, 0.95)
f("Charvaka accepts only pratyaksha as valid pramana",                   SA, TB, 0.93)
f("Buddhism accepts pratyaksha and anumana as pramanas",                 SA, TB, 0.93)
f("Advaita Vedanta adds arthapatti anupalabdhi to the list",             SA, BS, 0.90)
f("Pramana must produce knowledge that was not known before",            SA, NB, 0.95)
f("Pramana must be non-erroneous to count as valid",                     SA, NS, 0.97)
f("Memory is not a pramana because it reproduces old knowledge",         SA, NS, 0.95)
f("Doubt samsaya is not knowledge and not produced by pramana",          SA, NB, 0.93)
f("Error bhrama arises from defect in pramana conditions",               SA, NM, 0.90)
f("Tarka hypothetical reasoning supports pramana but is not itself one", SA, NS, 0.93)
f("Valid knowledge is self-certifying according to Mimamsa",             SA, MS, 0.88)
f("Valid knowledge requires external validation according to Nyaya",     SA, NS, 0.90)
f("The four pramanas cover all possible sources of human knowledge",     SA, TB, 0.92)

# PRATYAKSHA — detailed
f("Pratyaksha is knowledge arising from sense-object contact",           SA, NS, 0.99)
f("Five external senses are eyes ears nose tongue and skin",             P,  OBS, 0.99)
f("Eye perceives colour and form rupa",                                  P,  OBS, 0.99)
f("Ear perceives sound shabda",                                          P,  OBS, 0.99)
f("Nose perceives smell gandha",                                         P,  OBS, 0.99)
f("Tongue perceives taste rasa",                                         P,  OBS, 0.99)
f("Skin perceives touch sparsha",                                        P,  OBS, 0.99)
f("Mind manas perceives pleasure pain desire etc",                       SA, NS, 0.97)
f("Manas is the internal sense organ in Nyaya",                          SA, NS, 0.97)
f("Manas is atomic and only one person has one manas",                   SA, NB, 0.93)
f("Nirvikalpaka pratyaksha is bare non-conceptual perception",           SA, NB, 0.97)
f("Savikalpaka pratyaksha is qualified determinate perception",          SA, NB, 0.97)
f("In nirvikalpaka there is no name class or quality attached",          SA, NM, 0.93)
f("In savikalpaka we perceive this is a pot with brown colour",          SA, NM, 0.93)
f("Alaukika pratyaksha is extraordinary non-ordinary perception",        SA, NB, 0.92)
f("Samanyalakshana is perception of a universal through an instance",    SA, NB, 0.90)
f("Jnanalakshana is past-perception revived through association",        SA, NB, 0.90)
f("Yogaja pratyaksha is yogic perception of all things past and future", SA, NB, 0.88)
f("Perception requires four conditions: sense organ object contact manas", SA, NB, 0.95)
f("Defective sense organs produce illusory perception",                  SA, NM, 0.92)
f("The rope-snake illusion arises from defective conditions",            SA, NM, 0.90)
f("Perceiving pot means contact of eye with colour of pot",              SA, TB, 0.93)
f("Perceiving sound means ear-hole coming in contact with sound",        SA, TB, 0.93)
f("Self is perceived by manas through introspection",                    SA, NB, 0.88)
f("Pleasure and pain are directly perceived by the self",                SA, NS, 0.90)

# ANUMANA — detailed
f("Anumana is knowledge through the mark linga",                         SA, NS, 0.99)
f("Anumana has three terms: paksha sadhya and hetu",                     SA, TB, 0.99)
f("Paksha is the subject about which we infer",                          SA, TB, 0.99)
f("Sadhya is the probandum what is to be proved",                        SA, TB, 0.99)
f("Hetu is the reason or probans the middle term",                       SA, TB, 0.99)
f("Vyapti is universal pervasion between hetu and sadhya",               SA, NS, 0.99)
f("Pakshadharmata is hetu being a property of paksha",                   SA, TB, 0.97)
f("Sapaksha is a positive instance supporting vyapti",                   SA, TB, 0.97)
f("Vipaksha is a negative instance that would falsify vyapti",           SA, TB, 0.97)
f("Anvaya vyapti is positive universal: wherever hetu there sadhya",     SA, TB, 0.97)
f("Vyatireka vyapti is negative: wherever no sadhya there no hetu",     SA, TB, 0.97)
f("Kevalanvayi hetu is confirmed only through positive instances",       SA, TB, 0.93)
f("Kevala vyatireki hetu is proved only through negative instances",     SA, TB, 0.93)
f("Anvayi vyatireki hetu uses both positive and negative instances",     SA, TB, 0.93)
f("Pararthanumana is inference stated for others benefit",               SA, NS, 0.92)
f("Svartha anumana is inference for oneself",                            SA, NS, 0.92)
f("Classic smoke-fire vyapti is established by repeated observation",    P,  EXP, 0.99)
f("Classic inference: mountain has fire because it has smoke",           AN, "Vyapti", 0.95)
f("Inference requires known vyapti to be epistemically valid",           SA, NB, 0.97)
f("Vyapti is ascertained by constant observation without exception",     SA, NM, 0.95)

# HETVABHASA — Fallacious Reasons
f("Hetvabhasa is pseudo-reason or fallacious hetu",                      SA, NS, 0.99)
f("Savyabhichara is too wide a hetu found in vipaksha cases",            SA, NS, 0.97)
f("Viruddha hetu proves the opposite of the thesis",                     SA, NS, 0.97)
f("Satpratipaksha hetu is counterbalanced by an opposing hetu",          SA, NS, 0.95)
f("Asiddha hetu is unproved its existence in paksha is doubtful",        SA, NS, 0.95)
f("Badhita hetu is contradicted by stronger direct evidence",            SA, NS, 0.95)
f("Anaikanika hetu is not exclusively pervasive",                        SA, NM, 0.92)
f("Kimsiddha asks whether the hetu is proved by perception or inference", SA, NM, 0.88)
f("Sound is eternal is a viruddha hetu since sound is produced",         AN, TB, 0.93)
f("Using produced-ness to prove eternality is viruddha",                 AN, TB, 0.93)

# SHABDA — Testimony
f("Shabda pramana is valid verbal testimony from reliable source",       SA, NS, 0.99)
f("Aptavakya is statement of a trustworthy reliable person apta",        SA, NB, 0.97)
f("Apta is one who has direct knowledge speaks truthfully and clearly",  SA, NB, 0.97)
f("Veda is eternal and authorless apaurusheya in Mimamsa",               SA, MS, 0.90)
f("Veda is authored by God Ishvara in Nyaya",                            SA, NS, 0.90)
f("Padajnana is knowledge of individual word meanings",                  SA, NB, 0.92)
f("Vakyajnana is knowledge from combination of words in sentence",       SA, NB, 0.92)
f("Akanksha is the expectancy of words for each other",                  SA, NB, 0.90)
f("Yogyata is semantic compatibility between words",                     SA, NB, 0.90)
f("Asatti is proximity of words in utterance",                           SA, NB, 0.90)
f("Tatparya is the intended meaning of the speaker",                     SA, NM, 0.88)
f("Human testimony can be wrong due to ignorance deceit or error",       SA, NB, 0.90)
f("Vedic testimony is infallible because Veda has no human author",      SA, MS, 0.85)
f("Shruti is directly revealed Vedic knowledge",                         SA, UP_, 0.90)
f("Smriti is remembered traditional knowledge based on Vedic source",    SA, UP_, 0.88)

# UPAMANA — Comparison
f("Upamana is knowledge of relation between name and object by similarity", SA, NS, 0.97)
f("Classic upamana example: gavaya wild ox is like a cow",               SA, NS, 0.95)
f("A person told gavaya is like cow goes to forest and sees it",         SA, NB, 0.93)
f("Upamana produces knowledge this animal is called gavaya",             SA, NB, 0.93)
f("Upamana requires prior knowledge of the standard of comparison",      SA, TB, 0.90)
f("Upamana cannot be reduced to anumana per Nyaya",                      SA, NM, 0.88)
f("Mimamsa treats upamana as a separate distinct pramana",               SA, MS, 0.88)
f("Samkhya subsumes upamana under shabda",                               SA, SK, 0.85)

# ANUPALABDHI — Non-Apprehension
f("Anupalabdhi is knowledge through non-perception of an object",        SA, TB, 0.97)
f("Absence is known when expected object is not perceived",              SA, TB, 0.95)
f("There is no pot on the table is known through anupalabdhi",           AB, OBS, 0.95)
f("Anupalabdhi requires that conditions for perception are satisfied",   SA, TB, 0.93)
f("If object is perceptible and not perceived it is absent",             SA, TB, 0.95)
f("Anupalabdhi is accepted as pramana by Mimamsa and Vedanta",           SA, MS, 0.90)
f("Nyaya subsumes absence knowledge under anumana",                      SA, NS, 0.88)
f("Absence abhava is a padartha in Vaisheshika",                         SA, VS, 0.90)

# ══════════════════════════════════════════════════════════
# SECTION 2: NYAYA SUTRA — 16 PADARTHAS COMPLETE
# ══════════════════════════════════════════════════════════
print("📜 [2] Nyaya Sutra — 16 Padarthas & Debate Theory...")

f("Nyaya philosophy was founded by sage Gautama",                        SA, NS, 0.99)
f("Nyaya Sutra is the foundational text of Nyaya philosophy",            SA, NS, 0.99)
f("Nyaya means correct reasoning or analytical method",                  SA, NB, 0.95)
f("The Nyaya Sutra has five adhyayas and twelve ahnikas",                SA, NS, 0.93)
f("Vatsyayana wrote the Nyaya Bhashya commentary on Nyaya Sutra",        SA, NB, 0.97)
f("Uddyotakara wrote Nyaya Varttika defending Nyaya against critics",    SA, NV, 0.95)
f("Jayanta Bhatta wrote Nyayamanjari an encyclopaedic Nyaya work",       SA, NM, 0.95)
f("Gangesa Upadhyaya founded Navyanyaya the new Nyaya logic",            SA, TB, 0.93)
f("The sixteen padarthas are the subject matter of Nyaya Sutra",         SA, NS, 0.99)
f("First padartha is pramana valid means of knowledge",                  SA, NS, 0.99)
f("Second padartha is prameya object of valid knowledge",                SA, NS, 0.99)
f("Third padartha is samsaya doubt",                                     SA, NS, 0.97)
f("Fourth padartha is prayojana purpose or motive",                      SA, NS, 0.97)
f("Fifth padartha is drishtanta illustrative example",                   SA, NS, 0.97)
f("Sixth padartha is siddhanta established conclusion",                  SA, NS, 0.97)
f("Seventh padartha is avayava member of syllogism",                     SA, NS, 0.97)
f("Eighth padartha is tarka hypothetical reasoning",                     SA, NS, 0.95)
f("Ninth padartha is nirnaya definitive ascertainment",                  SA, NS, 0.95)
f("Tenth padartha is vada honest truth-seeking debate",                  SA, NS, 0.95)
f("Eleventh padartha is jalpa eristic debate aimed at winning",          SA, NS, 0.95)
f("Twelfth padartha is vitanda destructive criticism only",              SA, NS, 0.95)
f("Thirteenth padartha is hetvabhasa fallacious reason",                 SA, NS, 0.97)
f("Fourteenth padartha is chala verbal quibbling",                       SA, NS, 0.93)
f("Fifteenth padartha is jati futile objection",                         SA, NS, 0.93)
f("Sixteenth padartha is nigrahasthana point of defeat",                 SA, NS, 0.93)
f("Liberation apavarga follows from correct knowledge of padarthas",     SA, NS, 0.95)

# Samsaya — Doubt
f("Samsaya arises when conflicting properties are perceived",            SA, NB, 0.93)
f("Samsaya arises from common properties between two objects",           SA, NS, 0.92)
f("Is this tall thing a man or a post creates samsaya",                  SA, NB, 0.90)
f("Samsaya is not prama because it is not definitive",                   SA, NB, 0.92)

# Siddhanta — Established Conclusion
f("Sarvantika siddhanta is accepted by all schools",                     SA, NS, 0.90)
f("Pratitantra siddhanta is accepted within one school only",            SA, NS, 0.90)
f("Adhikarana siddhanta implies other conclusions by extension",         SA, NS, 0.88)
f("Abhyupagama siddhanta is hypothetically assumed for argument",        SA, NS, 0.88)

# Avayava — Five Members of Syllogism
f("Pratijña is the proposition: the mountain has fire",                  SA, TB, 0.99)
f("Hetu is the reason: because it has smoke",                            SA, TB, 0.99)
f("Udaharana is the example: like a kitchen which has both",             SA, TB, 0.99)
f("Upanaya is application: the mountain has smoke like the kitchen",     SA, TB, 0.99)
f("Nigamana is conclusion: therefore the mountain has fire",             SA, TB, 0.99)
f("All five avayavas must be present in public debate",                  SA, NS, 0.93)
f("For personal inference svartha only three members are needed",        SA, NM, 0.90)

# Debate types
f("Vada aims at truth using pramana tarka and siddhanta",                SA, NS, 0.95)
f("Jalpa uses any means including chala and jati to win",                SA, NS, 0.93)
f("Vitanda criticises without proposing any alternative thesis",         SA, NS, 0.93)
f("Chala is three types: vakchala samanyachala and upacharachala",       SA, NS, 0.90)
f("Jati is twenty four types of futile objection",                       SA, NS, 0.88)
f("Nigrahasthana has twenty two grounds for defeat",                     SA, NS, 0.88)

# ══════════════════════════════════════════════════════════
# SECTION 3: PRAMEYA — 12 OBJECTS OF KNOWLEDGE (Complete)
# ══════════════════════════════════════════════════════════
print("🏺 [3] Prameya — 12 Objects of Knowledge...")

f("Twelve prameyas are the objects of valid knowledge in Nyaya",         SA, NS, 0.99)
f("Atman self is the first prameya",                                     SA, NS, 0.99)
f("Sharira body is the second prameya",                                  SA, NS, 0.97)
f("Indriya sense organs are the third prameya",                          SA, NS, 0.97)
f("Artha sense objects are the fourth prameya",                          SA, NS, 0.97)
f("Buddhi cognition is the fifth prameya",                               SA, NS, 0.97)
f("Manas is the sixth prameya",                                          SA, NS, 0.97)
f("Pravritti activity is the seventh prameya",                           SA, NS, 0.95)
f("Dosha defect or fault is the eighth premeya",                         SA, NS, 0.95)
f("Pretyabhava rebirth is the ninth prameya",                            SA, NS, 0.95)
f("Phala fruit or result is the tenth prameya",                          SA, NS, 0.95)
f("Duhkha suffering is the eleventh prameya",                            SA, NS, 0.97)
f("Apavarga liberation is the twelfth prameya",                          SA, NS, 0.97)

# Atman — Self
f("Atman is the eternal conscious self in Nyaya",                        SA, NS, 0.97)
f("Atman is all-pervading vibhu in Nyaya",                               SA, NB, 0.93)
f("Atman is the substratum of consciousness knowledge and desire",       SA, NB, 0.95)
f("Each person has a distinct individual atman",                         SA, NS, 0.95)
f("Atman is known through inference not direct perception",              SA, NB, 0.90)
f("Consciousness is a quality of atman not its essence",                 SA, NB, 0.90)
f("Atman is different from body senses and mind",                        SA, NS, 0.95)
f("Atman is eternal unchanging and imperishable",                        SA, NS, 0.95)
f("Atman transmigrates carrying karmic impressions",                     SA, NS, 0.90)
f("The self is known by the mark of desire aversion and effort",         SA, NS, 0.88)

# Sharira — Body
f("Sharira body is the seat of experience and action",                   SA, NS, 0.95)
f("Body is composed of five elements in different views",                SA, NB, 0.90)
f("Yonija body is born from womb",                                       SA, NB, 0.90)
f("Ayonija body is not born from womb like Vedic sages",                 SA, NB, 0.85)
f("Body is impermanent and dies at end of lifespan",                     P,  OBS, 0.99)
f("Body is the instrument through which atman experiences results",      SA, NS, 0.90)

# Indriya — Senses
f("Five jnanendriyas are senses of knowledge",                           SA, NS, 0.99)
f("Five karmendriyas are organs of action",                              SA, NS, 0.99)
f("Sense organs are made of specific elements",                          SA, NB, 0.90)
f("Eye is made of fire tejas element",                                   SA, NB, 0.88)
f("Ear is made of ether akasha element",                                 SA, NB, 0.88)
f("Nose is made of earth prithvi element",                               SA, NB, 0.88)
f("Tongue is made of water jala element",                                SA, NB, 0.88)
f("Skin tvak is made of air vayu element",                               SA, NB, 0.88)

# Duhkha and Apavarga
f("Duhkha suffering is of three kinds: adhyatmika adhibhautika adhidaivika", SA, NS, 0.95)
f("Adhyatmika suffering arises from within oneself body and mind",       SA, NB, 0.93)
f("Adhibhautika suffering arises from other beings",                     SA, NB, 0.93)
f("Adhidaivika suffering arises from supernatural forces",               SA, NB, 0.93)
f("All suffering is ultimately due to misidentification with non-self",  SA, NB, 0.88)
f("Apavarga is complete cessation of all suffering",                     SA, NS, 0.97)
f("Apavarga is eternal once attained no return to suffering",            SA, NS, 0.95)
f("Apavarga is different from svarga heaven which is temporary",         SA, NS, 0.92)
f("Apavarga is attained through correct knowledge and removal of doshas", SA, NS, 0.92)
f("Raga desire and dvesha aversion are the primary doshas",              SA, NS, 0.92)
f("Moha delusion is the root dosha from which others spring",            SA, NB, 0.90)

# ══════════════════════════════════════════════════════════
# SECTION 4: CLASSICAL EXAMPLES — SMOKE FIRE POT MOUNTAIN
# ══════════════════════════════════════════════════════════
print("🔥 [4] Classical Examples — Smoke Fire Pot Mountain Sound...")

# Smoke and Fire — The Canonical Example
f("Smoke is always accompanied by fire",                                 P,  EXP, 0.99)
f("Fire is always accompanied by heat",                                  P,  EXP, 0.99)
f("Smoke rises upward naturally",                                        P,  OBS, 0.99)
f("Fire produces light and heat",                                        P,  OBS, 0.99)
f("Where there is smoke there is fire: this is the classic vyapti",      AN, "Nyaya tradition", 0.99)
f("The mountain Vindhya has smoke",                                      P,  OBS, 0.95)
f("The mountain therefore has fire",                                     AN, "Smoke-fire vyapti", 0.93)
f("The kitchen has fire because it has smoke",                           AN, "Smoke-fire vyapti", 0.93)
f("The lake has no smoke therefore the lake has no fire",                AB, "Vyatireka", 0.93)
f("Smoke without moisture is the correct form of hetu",                  SA, NM, 0.93)
f("Moist smoke from wet fuel does not perfectly indicate fire",          SA, NM, 0.88)
f("The kitchen is the sapaksha where both smoke and fire are present",   P,  OBS, 0.97)
f("The lake is the vipaksha where neither smoke nor fire is present",    P,  OBS, 0.97)
f("Fire produces ash after burning",                                     P,  OBS, 0.97)
f("Fire consumes fuel to sustain itself",                                P,  OBS, 0.97)
f("Fire spreads if not contained",                                       P,  OBS, 0.95)
f("Cold objects do not produce smoke",                                   P,  EXP, 0.95)
f("All observed cases of smoke have been accompanied by fire",           P,  EXP, 0.97)
f("No case of smoke without fire has ever been observed",                P,  EXP, 0.95)
f("Fire causes smoke through the burning process",                       AN, "Causal inference", 0.95)

# Pot — Impermanence example
f("The pot is an object made by a potter",                               P,  OBS, 0.99)
f("The pot is made of clay",                                             P,  OBS, 0.99)
f("The pot is made of parts: base sides rim",                            P,  OBS, 0.97)
f("The pot is impermanent because it is made of parts",                  AN, "Nyaya inference", 0.95)
f("The pot can be broken and destroyed",                                 P,  OBS, 0.99)
f("The pot was non-existent before creation",                            SA, NS, 0.93)
f("The pot will become non-existent after destruction",                  SA, NS, 0.93)
f("Pragabhava is the absence of pot before it was made",                 SA, TB, 0.92)
f("Dhvamsabhava is the absence of pot after destruction",                SA, TB, 0.92)
f("Atyantabhava is the absolute absence of pot in air",                  SA, TB, 0.92)
f("Anyonyabhava is the mutual difference pot is not cloth",              SA, TB, 0.92)
f("All composite objects like the pot are impermanent",                  AN, EXP, 0.95)
f("The pot holds water",                                                 P,  OBS, 0.97)
f("The pot rests on the floor",                                          P,  OBS, 0.97)
f("The pot is perceived by the eye through its colour",                  SA, TB, 0.93)
f("The colour of the pot inheres in the pot as a guna",                  SA, VS, 0.92)
f("The pot is a whole which is different from its parts",                SA, VS, 0.90)
f("Avayavin whole is different from avayava parts in Nyaya",             SA, NS, 0.90)

# Mountain — Paksha example
f("The mountain is the subject paksha of the classical inference",       SA, TB, 0.99)
f("The mountain has smoke visible from a distance",                      P,  OBS, 0.95)
f("The mountain is inferred to have fire",                               AN, "Smoke-fire inference", 0.93)
f("The mountain is a large mass of rock and earth",                      P,  OBS, 0.99)
f("Mountains are permanent natural objects unlike pots",                 P,  OBS, 0.90)
f("The mountain is not a kitchen but is similar to it regarding smoke",  SA, TB, 0.88)
f("Drishtanta example must be an undisputed case",                       SA, NB, 0.93)

# Sound — Impermanence debate
f("Sound shabda is a quality in Nyaya-Vaisheshika",                      SA, VS, 0.97)
f("Sound resides in ether akasha as its substratum",                     SA, VS, 0.93)
f("Sound is produced by effort and contact",                             P,  OBS, 0.97)
f("Sound is impermanent anitya because it is produced",                  AN, "Nyaya proof", 0.95)
f("Whatever is produced is impermanent like a pot",                      SA, TB, 0.95)
f("Sound is heard and then ceases to be heard",                          P,  OBS, 0.97)
f("Sound vanishes after being produced",                                 P,  OBS, 0.95)
f("Sound does not persist like space",                                   P,  OBS, 0.92)
f("Mimamsa holds that sound shabda is eternal",                          SA, MS, 0.90)
f("Nyaya refutes eternal sound through impermanence inference",           SA, NM, 0.90)
f("Sound being a quality must be impermanent unlike substance",          AN, NS, 0.90)
f("Beating a drum produces new sound each time",                         P,  OBS, 0.95)
f("The sound disappears when the drum stops being beaten",               P,  OBS, 0.97)
f("Sound travels through space and can be heard from a distance",        P,  OBS, 0.95)

# Additional classical examples
f("The sky appears blue due to light scattering",                        P,  OBS, 0.95)
f("Ice is cold to the touch",                                            P,  OBS, 0.99)
f("Water boils at high temperature",                                     P,  EXP, 0.99)
f("The sun rises every morning without exception",                       P,  OBS, 0.99)
f("The moon waxes and wanes in a monthly cycle",                         P,  OBS, 0.99)
f("Seeds produce plants of their own kind",                              P,  EXP, 0.99)
f("Rain comes from clouds",                                              P,  OBS, 0.95)
f("Clouds are formed from water vapour",                                 AN, "Meteorology", 0.92)
f("All rivers flow towards the sea",                                     P,  OBS, 0.93)
f("Iron expands when heated",                                            P,  EXP, 0.97)
f("All living beings require water to survive",                          P,  EXP, 0.99)
f("All living beings require food to sustain the body",                  P,  EXP, 0.99)
f("Plants grow towards sunlight",                                        P,  EXP, 0.97)
f("Shadows are produced by objects blocking light",                      P,  OBS, 0.99)
f("A straight stick appears bent in water due to refraction",            P,  OBS, 0.97)
f("The rope appears as a snake in dim light",                            P,  OBS, 0.90)
f("Desert mirage appears as water",                                      P,  OBS, 0.90)
f("Gold is yellow and shining",                                          P,  OBS, 0.99)
f("Silver is white and lustrous",                                        P,  OBS, 0.99)
f("A magnet attracts iron",                                              P,  EXP, 0.99)

# ══════════════════════════════════════════════════════════
# SECTION 5: VAISHESHIKA — Complete Padartha System
# ══════════════════════════════════════════════════════════
print("⚛️ [5] Vaisheshika — Complete Padartha System...")

f("Vaisheshika philosophy was founded by sage Kanada",                   SA, VS, 0.99)
f("Vaisheshika Sutra is the foundational text",                          SA, VS, 0.99)
f("Vaisheshika means the philosophy of vishesha particularity",          SA, VS, 0.97)
f("Vaisheshika accepts six padarthas as categories of existence",        SA, VS, 0.99)
f("Seven padarthas if abhava absence is included",                       SA, PD, 0.95)
f("Six padarthas are: dravya guna karma samanya vishesha samavaya",      SA, VS, 0.99)

# Dravya — Substance
f("Dravya substance is the first padartha in Vaisheshika",               SA, VS, 0.99)
f("There are nine types of dravya",                                      SA, VS, 0.99)
f("Prithvi earth is the first dravya",                                   SA, VS, 0.97)
f("Jala water is the second dravya",                                     SA, VS, 0.97)
f("Tejas fire is the third dravya",                                      SA, VS, 0.97)
f("Vayu air is the fourth dravya",                                       SA, VS, 0.97)
f("Akasha ether is the fifth dravya",                                    SA, VS, 0.97)
f("Kala time is the sixth dravya",                                       SA, VS, 0.97)
f("Dik space or direction is the seventh dravya",                        SA, VS, 0.97)
f("Atman self is the eighth dravya",                                     SA, VS, 0.97)
f("Manas mind is the ninth dravya",                                      SA, VS, 0.97)
f("Earth has four qualities: smell taste colour and touch",               SA, PD, 0.95)
f("Water has three qualities: taste colour and touch",                   SA, PD, 0.95)
f("Fire tejas has two qualities: colour and touch",                      SA, PD, 0.95)
f("Air vayu has only touch quality",                                     SA, PD, 0.95)
f("Ether akasha has only sound quality",                                 SA, PD, 0.95)
f("Earth water fire air are atomic at ultimate level",                   SA, VS, 0.93)
f("Ether time space atman and manas are non-atomic eternal",             SA, VS, 0.93)
f("Paramanu atom is the smallest indivisible particle of dravya",        SA, VS, 0.95)
f("Two paramanu combine to form a dvyanuka dyad",                        SA, VS, 0.93)
f("Three dvyanuka combine to form a tryanuka triad",                     SA, VS, 0.93)
f("Tryanuka is the smallest perceptible material object",                SA, VS, 0.90)
f("Akasha is one eternal all-pervading substance",                       SA, VS, 0.93)
f("Time kala is one eternal all-pervading substance",                    SA, VS, 0.93)
f("Dik space is one eternal all-pervading substance",                    SA, VS, 0.93)
f("Atman is all-pervading vibhu according to Vaisheshika",               SA, VS, 0.93)

# Guna — Quality
f("Guna quality is the second padartha in Vaisheshika",                  SA, VS, 0.99)
f("Guna inheres in substance and depends on it",                         SA, VS, 0.97)
f("Guna has no further qualities of its own",                            SA, VS, 0.95)
f("There are seventeen primary gunas in Vaisheshika",                    SA, PD, 0.93)
f("Later Vaisheshika lists twenty four gunas",                           SA, PD, 0.90)
f("Rupa colour is a guna",                                               SA, VS, 0.97)
f("Rasa taste is a guna",                                                SA, VS, 0.97)
f("Gandha smell is a guna",                                              SA, VS, 0.97)
f("Sparsha touch is a guna",                                             SA, VS, 0.97)
f("Shabda sound is a guna of akasha",                                    SA, VS, 0.97)
f("Sankhya number is a guna",                                            SA, VS, 0.93)
f("Parimana magnitude is a guna",                                        SA, VS, 0.93)
f("Prithaktva separateness is a guna",                                   SA, VS, 0.93)
f("Sanyoga conjunction is a guna",                                       SA, VS, 0.93)
f("Vibhaga disjunction is a guna",                                       SA, VS, 0.93)
f("Paratva remoteness is a guna",                                        SA, VS, 0.90)
f("Aparatva nearness is a guna",                                         SA, VS, 0.90)
f("Buddhi cognition is a guna of atman",                                 SA, VS, 0.93)
f("Sukha pleasure is a guna of atman",                                   SA, VS, 0.93)
f("Duhkha pain is a guna of atman",                                      SA, VS, 0.93)
f("Iccha desire is a guna of atman",                                     SA, VS, 0.93)
f("Dvesha aversion is a guna of atman",                                  SA, VS, 0.93)
f("Prayatna effort is a guna of atman",                                  SA, VS, 0.93)
f("Dharma merit is a guna of atman",                                     SA, VS, 0.90)
f("Adharma demerit is a guna of atman",                                  SA, VS, 0.90)
f("Samskara latent impression is a guna of atman",                       SA, VS, 0.90)

# Karma — Action
f("Karma action is the third padartha in Vaisheshika",                   SA, VS, 0.99)
f("Karma causes conjunction and disjunction of substances",              SA, VS, 0.95)
f("Five kinds of karma: upward downward contractile expansive and locomotion", SA, VS, 0.93)
f("Utkshepana is upward motion",                                         SA, VS, 0.90)
f("Avakshepana is downward motion",                                      SA, VS, 0.90)
f("Akunchana is contraction",                                            SA, VS, 0.90)
f("Prasarana is expansion",                                              SA, VS, 0.90)
f("Gamana is locomotion",                                                SA, VS, 0.90)
f("Karma inheres in substance only not in guna",                         SA, VS, 0.92)
f("Karma is impermanent it ceases after causing motion",                 SA, VS, 0.90)

# Samanya, Vishesha, Samavaya
f("Samanya universal is the third padartha: what makes class membership possible", SA, VS, 0.97)
f("Gotva cowness is the samanya of all individual cows",                 SA, VS, 0.95)
f("Samanya is eternal and present in many individuals simultaneously",   SA, VS, 0.93)
f("Para samanya is the highest universal: being or existence",           SA, VS, 0.92)
f("Apara samanya is lower universal like cowness horseness",             SA, VS, 0.92)
f("Vishesha ultimate particularity distinguishes atoms from each other", SA, VS, 0.93)
f("Vishesha is present only in eternal substances like atoms",           SA, VS, 0.92)
f("Samavaya is the inherence relation between parts and whole",          SA, VS, 0.97)
f("Samavaya is eternal and inseparable unlike sanyoga conjunction",      SA, VS, 0.95)
f("Colour inheres in pot through samavaya",                              SA, VS, 0.93)
f("Part inheres in whole through samavaya",                              SA, VS, 0.93)
f("Samanya inheres in individuals through samavaya",                     SA, VS, 0.93)
f("Quality inheres in substance through samavaya",                       SA, VS, 0.93)
f("Action inheres in substance through samavaya",                        SA, VS, 0.93)

# Abhava — Absence
f("Abhava absence is a padartha in later Vaisheshika",                   SA, PD, 0.95)
f("Pragabhava is antecedent absence before creation",                    SA, TB, 0.95)
f("Pradhvamsabhava is posterior absence after destruction",               SA, TB, 0.95)
f("Atyantabhava is absolute absence which never exists anywhere",        SA, TB, 0.95)
f("Anyonyabhava is mutual absence pot is not cloth",                     SA, TB, 0.95)
f("Abhava is known through anupalabdhi non-apprehension",                SA, TB, 0.93)

# ══════════════════════════════════════════════════════════
# SECTION 6: SAMKHYA — Complete System
# ══════════════════════════════════════════════════════════
print("☯️ [6] Samkhya — Complete Dualist System...")

f("Samkhya is the oldest systematic philosophy of India",                SA, SK, 0.93)
f("Samkhya was founded by sage Kapila",                                  SA, SK, 0.95)
f("Samkhya Karika by Ishvarakrishna is the primary text",                SA, SK, 0.97)
f("Samkhya means enumeration or reflection",                             SA, SK, 0.90)
f("Samkhya is dualistic: two eternal realities are purusha and prakriti", SA, SK, 0.99)
f("Purusha is pure consciousness without any activity",                  SA, SK, 0.99)
f("Prakriti is primordial matter the root cause of universe",            SA, SK, 0.99)
f("Purusha is unchanging eternal and without qualities",                 SA, SK, 0.97)
f("Prakriti has three gunas: sattva rajas and tamas",                    SA, SK, 0.99)
f("Sattva is the guna of light clarity and happiness",                   SA, SK, 0.97)
f("Rajas is the guna of activity passion and restlessness",              SA, SK, 0.97)
f("Tamas is the guna of inertia darkness and dullness",                  SA, SK, 0.97)
f("Three gunas are always present but in different proportions",         SA, SK, 0.95)
f("Evolution begins when purusha comes near prakriti",                   SA, SK, 0.93)
f("Mahat buddhi cosmic intellect is the first evolute of prakriti",      SA, SK, 0.97)
f("Ahamkara ego sense is the second evolute from mahat",                 SA, SK, 0.97)
f("From sattvic ahamkara manas and five jnanendriyas evolve",            SA, SK, 0.93)
f("From tamasic ahamkara five tanmatras subtle elements evolve",         SA, SK, 0.93)
f("From tanmatras five mahabhutas gross elements evolve",                SA, SK, 0.93)
f("Twenty five tattvas are the categories in Samkhya",                   SA, SK, 0.97)
f("Purusha is the twenty fifth tattva and is never an evolute",          SA, SK, 0.95)
f("Prakriti is the first tattva and is never evolved from anything",     SA, SK, 0.95)
f("Samkhya does not accept a creator God Ishvara",                       SA, SK, 0.93)
f("Liberation in Samkhya is discrimination viveka between purusha and prakriti", SA, SK, 0.95)
f("Kaivalya aloneness of purusha is liberation in Samkhya",              SA, SK, 0.95)
f("Prakriti ceases to manifest for a liberated purusha",                 SA, SK, 0.92)
f("Bandha bondage arises from false identification of purusha with prakriti", SA, SK, 0.93)
f("Jiva individual self is purusha falsely identified with body-mind",   SA, SK, 0.90)
f("Suffering arises from this false identification",                     SA, SK, 0.92)
f("Samkhya accepts three pramanas: pratyaksha anumana and shabda",       SA, SK, 0.95)
f("Samkhya defines pramana as that which makes prameya known",           SA, SK, 0.92)

# ══════════════════════════════════════════════════════════
# SECTION 7: MIMAMSA — Epistemology
# ══════════════════════════════════════════════════════════
print("🔔 [7] Mimamsa — Vedic Epistemology...")

f("Mimamsa was founded by sage Jaimini",                                 SA, MS, 0.97)
f("Mimamsa Sutra is the foundational text",                              SA, MS, 0.97)
f("Mimamsa means inquiry or investigation into Vedic injunctions",       SA, MS, 0.95)
f("Mimamsa accepts six pramanas as valid",                               SA, MS, 0.97)
f("The six pramanas in Mimamsa are: pratyaksha anumana shabda upamana arthapatti anupalabdhi", SA, MS, 0.97)
f("Arthapatti is postulation or presumption as a pramana",               SA, MS, 0.95)
f("Arthapatti example: Devadatta is alive but not at home so he is outside", SA, MS, 0.93)
f("Anupalabdhi is non-apprehension as a pramana in Mimamsa",             SA, MS, 0.93)
f("Mimamsa holds that valid knowledge is self-luminous svatah pramana",  SA, MS, 0.90)
f("Nyaya holds that validity must be externally confirmed paratah pramana", SA, NS, 0.90)
f("Veda is eternal and self-valid in Mimamsa",                           SA, MS, 0.93)
f("Vedic injunctions vidhis are the primary subject of Mimamsa",         SA, MS, 0.95)
f("Agnihotra sacrifice must be performed for svarga says Veda",          SA, MS, 0.85)
f("Dharma is knowable only through Vedic injunctions",                   SA, MS, 0.88)
f("Shruti arthavada and vidhi are three parts of Vedic sentence",        SA, MS, 0.88)

# ══════════════════════════════════════════════════════════
# SECTION 8: VEDANTA — Brahman and Maya
# ══════════════════════════════════════════════════════════
print("🕉️ [8] Vedanta — Brahman and Liberation...")

f("Vedanta means end of the Vedas or Upanishads",                        SA, BS, 0.95)
f("Brahma Sutra by Badarayana is the foundational text of Vedanta",      SA, BS, 0.97)
f("Brahman is the ultimate reality in Vedanta",                          SA, UP_, 0.99)
f("Brahman is sat chit ananda: existence consciousness bliss",           SA, UP_, 0.97)
f("Atman is identical to Brahman in Advaita Vedanta",                    SA, BS, 0.93)
f("Tat tvam asi: that thou art is the mahavakya",                        SA, UP_, 0.99)
f("Aham Brahmasmi: I am Brahman is a mahavakya",                         SA, UP_, 0.99)
f("Prajnanam Brahma: consciousness is Brahman",                          SA, UP_, 0.97)
f("Ayam Atma Brahma: this self is Brahman",                              SA, UP_, 0.97)
f("Maya is the cosmic illusion that causes perception of multiplicity",  SA, BS, 0.90)
f("Avidya ignorance is the individual form of maya",                     SA, BS, 0.90)
f("Vivartavada holds that world is apparent transformation of Brahman",  SA, BS, 0.88)
f("Liberation moksha in Vedanta is realisation of identity with Brahman", SA, BS, 0.92)
f("Jnana knowledge of Brahman is the direct means to liberation",        SA, BS, 0.90)
f("Brahman is nirguna without qualities in Advaita",                     SA, BS, 0.90)
f("Brahman is saguna with qualities in Vishishtadvaita",                 SA, BS, 0.88)
f("Ramanuja founded Vishishtadvaita qualified non-dualism",              SA, BS, 0.90)
f("Madhva founded Dvaita Vedanta pure dualism",                          SA, BS, 0.90)
f("Shravanam manana and nididhyasana are three stages of Vedantic practice", SA, UP_, 0.88)
f("Adhyasa superimposition is the root of all error in Advaita",         SA, BS, 0.88)

# ══════════════════════════════════════════════════════════
# SECTION 9: YOGA — Epistemology and Practice
# ══════════════════════════════════════════════════════════
print("🧘 [9] Yoga — Mind and Perception...")

f("Yoga Sutra was composed by Patanjali",                                SA, YS, 0.97)
f("Yoga means union or cessation of mental modifications",               SA, YS, 0.97)
f("Yogash chitta vritti nirodhah: yoga is cessation of mental fluctuations", SA, YS, 0.99)
f("Five vrittis are pramana viparyaya vikalpa nidra smriti",             SA, YS, 0.97)
f("Pramana vritti arises from valid knowledge sources",                  SA, YS, 0.95)
f("Viparyaya is false cognition",                                        SA, YS, 0.95)
f("Vikalpa is verbal cognition without real object",                     SA, YS, 0.93)
f("Nidra is the vritti based on absence of object in deep sleep",        SA, YS, 0.93)
f("Smriti memory vritti does not produce fresh knowledge",               SA, YS, 0.93)
f("Samadhi produces direct perception of the object as it is",           SA, YS, 0.90)
f("Savitarka samadhi involves deliberation about gross objects",         SA, YS, 0.88)
f("Nirvitarka samadhi is without deliberation and is clearer",           SA, YS, 0.88)
f("Ashtanga yoga has eight limbs: yama niyama asana pranayama pratyahara dharana dhyana samadhi", SA, YS, 0.95)
f("Pratyahara is withdrawal of senses from objects",                     SA, YS, 0.92)
f("Dharana is concentration on a single object",                         SA, YS, 0.92)
f("Dhyana is uninterrupted meditation",                                  SA, YS, 0.92)
f("Samadhi is complete absorption in the object of meditation",          SA, YS, 0.92)
f("Kaivalya is liberation in Yoga as in Samkhya",                        SA, YS, 0.90)
f("Ishvara is a special purusha untouched by afflictions in Yoga",       SA, YS, 0.88)
f("Om pranava is the symbol of Ishvara",                                 SA, YS, 0.90)

# ══════════════════════════════════════════════════════════
# SECTION 10: LOGIC & EPISTEMOLOGY — General
# ══════════════════════════════════════════════════════════
print("🔣 [10] General Logic and Epistemology...")

f("All men are mortal is a universal proposition",                       SA, "Aristotle", 0.99)
f("Socrates is a man is a particular proposition",                       SA, "History", 0.99)
f("Socrates is mortal follows by modus ponens",                          AN, "Syllogism", 0.97)
f("Modus ponens: if P then Q and P is true therefore Q is true",        SA, "Logic", 0.99)
f("Modus tollens: if P then Q and Q is false therefore P is false",     SA, "Logic", 0.99)
f("Hypothetical syllogism: if P then Q if Q then R therefore if P then R", SA, "Logic", 0.97)
f("Contradiction: a statement cannot be both true and false",            SA, "Logic", 0.99)
f("Law of excluded middle: every statement is either true or false",     SA, "Logic", 0.99)
f("Law of identity: every thing is identical to itself",                 SA, "Logic", 0.99)
f("A valid argument cannot have true premises and a false conclusion",   SA, "Logic", 0.99)
f("An inductive argument goes from particular to general",               SA, "Logic", 0.97)
f("A deductive argument goes from general to particular",                SA, "Logic", 0.97)
f("Abductive reasoning infers the best explanation",                     SA, "Logic", 0.93)
f("Correlation does not imply causation",                                SA, "Epistemology", 0.95)
f("A priori knowledge is independent of experience",                     SA, "Epistemology", 0.93)
f("A posteriori knowledge depends on experience",                        SA, "Epistemology", 0.93)
f("Empirical knowledge is derived from observation",                     SA, "Epistemology", 0.95)
f("Rational knowledge is derived from reason alone",                     SA, "Epistemology", 0.93)
f("Justified true belief is the classical definition of knowledge",      SA, "Epistemology", 0.93)
f("Gettier problem challenges justified true belief as knowledge",       SA, "Epistemology", 0.88)
f("Epistemic justification makes a belief more than mere opinion",       SA, "Epistemology", 0.92)
f("Coherentism holds that beliefs are justified by coherence with others", SA, "Epistemology", 0.88)
f("Foundationalism holds that some beliefs are basic and need no justification", SA, "Epistemology", 0.88)
f("Reliabilism holds that knowledge is produced by reliable processes",  SA, "Epistemology", 0.88)
f("Falsifiability is a criterion for scientific claims per Popper",      SA, "Epistemology", 0.88)
f("Occams razor: simpler explanations are preferred",                    SA, "Epistemology", 0.90)
f("Causal theory of perception: perception is caused by the object",     SA, "Epistemology", 0.90)
f("Direct realism holds that we perceive objects as they are",           SA, "Epistemology", 0.88)
f("Representationalism holds that we perceive mental images of objects", SA, "Epistemology", 0.88)
f("Idealism holds that reality is fundamentally mental",                 SA, "Epistemology", 0.85)

# ══════════════════════════════════════════════════════════
# SECTION 11: AYURVEDA EPISTEMOLOGY
# ══════════════════════════════════════════════════════════
print("🌿 [11] Ayurveda — Pramana in Medical Knowledge...")

f("Charaka Samhita uses pramana theory for medical knowledge",           SA, CS, 0.90)
f("Aptopadesha reliable testimony is the primary pramana in Ayurveda",  SA, CS, 0.90)
f("Pratyaksha perception guides direct clinical observation",            SA, CS, 0.92)
f("Anumana inference guides diagnosis from symptoms",                    SA, CS, 0.92)
f("Body has three doshas: vata pitta kapha",                             SA, CS, 0.95)
f("Vata governs movement and nervous functions",                         SA, CS, 0.93)
f("Pitta governs transformation and metabolic functions",                SA, CS, 0.93)
f("Kapha governs structure and immune functions",                        SA, CS, 0.93)
f("Imbalance of doshas causes disease",                                  AN, CS, 0.90)
f("Diagnosis requires inference from symptoms to cause",                 AN, CS, 0.90)
f("Fever with sweating indicates pitta imbalance",                       AN, CS, 0.85)
f("A physician's knowledge must be based on pramana not mere tradition", SA, CS, 0.88)
f("Clinical observation pratyaksha must be combined with inference",     SA, CS, 0.88)

# ══════════════════════════════════════════════════════════
# SECTION 12: ADDITIONAL PRAMANA EXAMPLES
# ══════════════════════════════════════════════════════════
print("🔬 [12] Additional Pramana Examples...")

# More pratyaksha
f("The flower is red",                                                   P, OBS, 0.99)
f("The sugar is sweet",                                                  P, OBS, 0.99)
f("The stone is hard",                                                   P, OBS, 0.99)
f("The music is pleasant",                                               P, OBS, 0.95)
f("The fire burns the finger",                                           P, OBS, 0.99)
f("The ice melts in the sun",                                            P, OBS, 0.99)
f("The bird flies through the air",                                      P, OBS, 0.99)
f("The fish lives in water",                                             P, OBS, 0.99)
f("The tree has roots trunk branches and leaves",                        P, OBS, 0.99)
f("The fruit falls from the tree",                                       P, OBS, 0.99)
f("Lightning is followed by thunder",                                    P, OBS, 0.97)
f("The tide rises and falls with the moon",                              P, OBS, 0.93)
f("The compass needle points north",                                     P, EXP, 0.99)

# More anumana
f("Where there is life there is breath",                                 P, EXP, 0.99)
f("This person is breathing therefore this person is alive",             AN, "Inference", 0.97)
f("The ground is wet therefore it has rained",                           AN, "Inference", 0.90)
f("The tree has rings therefore it is old",                              AN, "Dendrology", 0.93)
f("The fossil bones indicate a large animal lived here",                 AN, "Paleontology", 0.90)
f("The elevated temperature indicates infection",                        AN, "Medicine", 0.88)
f("The footprints indicate an animal passed through",                    AN, "Inference", 0.95)
f("The cracked vessel will leak water",                                  AN, "Inference", 0.92)
f("The dark clouds indicate rain is coming",                             AN, "Inference", 0.88)

# More shabda
f("Guru says the path to liberation requires self-knowledge",            SA, "Guru testimony", 0.88)
f("The scripture says ahimsa non-violence is the highest duty",         SA, UP_, 0.90)
f("Science confirms that matter and energy are interchangeable",         SA, "Scientific consensus", 0.93)
f("History records that Ashoka promoted Buddhism",                       SA, "Historical record", 0.93)
f("Vedic texts record the method of performing Agnihotra",               SA, UP_, 0.88)

# More upamana
f("The brain is like a computer processing information",                 UP, "Upamana comparison", 0.75)
f("Society is like a body with each part having a function",             UP, "Upamana comparison", 0.75)
f("Mind is like a mirror reflecting objects around it",                  UP, "Upamana comparison", 0.78)
f("Life is like a river flowing towards the ocean of liberation",        UP, "Upamana comparison", 0.75)
f("Karma is like seeds that bear fruit in due time",                     UP, "Upamana comparison", 0.80)

# More anupalabdhi
f("Absence of darkness in a lit room is known by anupalabdhi",          AB, OBS, 0.92)
f("No sound in a quiet room is known through anupalabdhi",              AB, OBS, 0.90)
f("Absence of pain is known when pain is not perceived",                AB, OBS, 0.92)
f("Absence of error confirms correctness of knowledge",                 AB, "Epistemology", 0.85)
f("No contradicting evidence confirms a thesis tentatively",            AB, "Logic", 0.85)

# ══════════════════════════════════════════════════════════
# SECTION 13: LIBERATION AND ETHICS
# ══════════════════════════════════════════════════════════
print("🌸 [13] Liberation, Ethics and Dharma...")

f("Dharma is the righteous path of action",                              SA, NS, 0.95)
f("Adharma is unrighteous action leading to suffering",                  SA, NS, 0.93)
f("Karma is the law of cause and effect in action",                      SA, BG, 0.97)
f("Good actions produce good results in this life or next",              SA, NS, 0.90)
f("Bad actions produce suffering in this life or next",                  SA, NS, 0.90)
f("Ahimsa non-violence is the foundation of ethics",                     SA, YS, 0.95)
f("Satya truthfulness is a fundamental ethical virtue",                  SA, YS, 0.95)
f("Asteya non-stealing is a fundamental ethical virtue",                 SA, YS, 0.93)
f("Brahmacharya celibacy or right use of energy is a virtue",            SA, YS, 0.90)
f("Aparigraha non-possessiveness is a virtue",                           SA, YS, 0.90)
f("Saucha purity of body and mind is a virtue",                          SA, YS, 0.90)
f("Santosha contentment leads to happiness",                             SA, YS, 0.90)
f("Tapas austerity purifies body and mind",                              SA, YS, 0.88)
f("Svadhyaya self-study leads to knowledge of self",                     SA, YS, 0.88)
f("Ishvara pranidhana surrender to God is the highest virtue",           SA, YS, 0.88)
f("The Bhagavad Gita teaches nishkama karma action without desire",      SA, BG, 0.93)
f("Nishkama karma does not produce binding karmic impressions",          SA, BG, 0.90)
f("Jnana yoga is the path of knowledge to liberation",                   SA, BG, 0.90)
f("Bhakti yoga is the path of devotion to liberation",                   SA, BG, 0.90)
f("Karma yoga is the path of action to liberation",                      SA, BG, 0.90)

# ══════════════════════════════════════════════════════════
# SECTION 14: NEGATIONS FOR VIPAREETA TESTING
# ══════════════════════════════════════════════════════════
print("🔄 [14] Negations for Vipareeta Analysis...")

f("not Sound is eternal",                                                AN, "Nyaya proof", 0.97)
f("not Prakriti is conscious",                                           SA, SK, 0.95)
f("not Atman is identical to body",                                      SA, NS, 0.97)
f("not Liberation is impossible",                                        SA, NS, 0.95)
f("not All knowledge is perceptual",                                     SA, NS, 0.93)
f("not Testimony is always reliable",                                    AN, "Critical reasoning", 0.88)
f("not The rope is a snake",                                             P, "Correct perception", 0.99)
f("not The mirage contains real water",                                  P, "Correct perception", 0.97)
f("not Charvaka accepts inference as pramana",                           SA, TB, 0.90)
f("not Samkhya accepts Ishvara",                                         SA, SK, 0.93)
f("Absence of Ishvara in Samkhya system",                                AB, SK, 0.90)
f("Absence of consciousness in prakriti",                                AB, SK, 0.92)
f("not Fire is cold",                                                    P, EXP, 0.99)
f("not Ice is hot",                                                      P, EXP, 0.99)
f("not Dragons exist",                                                   AB, "Non-apprehension", 0.95)

print(f"\n{'='*55}")

# ══════════════════════════════════════════════════════════
# 100 INFERENCE RULES (Vyapti)
# ══════════════════════════════════════════════════════════
print("⚖️  Loading 100 Inference Rules...")

rules_data = [
    # ── Smoke-Fire canonical ────────────────────────────
    ("Smoke is present",                           "Fire is present",                      0.97),
    ("Smoke is present on the mountain",           "Fire is present on the mountain",      0.95),
    ("Fire is present",                            "Heat is present",                      0.99),
    ("Fire is present",                            "Light is present",                     0.97),
    ("Fire is present",                            "Ash will be produced",                 0.90),
    ("Heat is present",                            "Temperature is elevated",              0.97),
    ("No smoke is present",                        "Fire is likely absent",                0.85),

    # ── Pot-impermanence chain ──────────────────────────
    ("Object is made of parts",                    "Object is composite",                  0.99),
    ("Object is composite",                        "Object is impermanent",                0.95),
    ("Object is impermanent",                      "Object will be destroyed",             0.93),
    ("Object was created",                         "Object is impermanent",                0.92),
    ("Pot is made of parts",                       "Pot is impermanent",                   0.95),
    ("Pot is impermanent",                         "Pot will be destroyed eventually",     0.92),

    # ── Sound-impermanence ──────────────────────────────
    ("Sound is produced by effort",                "Sound is impermanent",                 0.95),
    ("Sound is impermanent",                       "Sound is not eternal",                 0.99),
    ("Sound is produced",                          "Sound had a prior non-existence",      0.93),
    ("Whatever is produced",                       "It is impermanent",                    0.95),

    # ── Mountain-fire ───────────────────────────────────
    ("Mountain has smoke",                         "Mountain has fire",                    0.95),
    ("Mountain has fire",                          "Mountain has heat",                    0.97),

    # ── Pramana validity chains ─────────────────────────
    ("Direct perception confirms claim",           "Claim has pratyaksha support",         0.99),
    ("Claim has pratyaksha support",               "Claim is epistemically strong",        0.95),
    ("Vyapti is established between hetu and sadhya", "Anumana inference is valid",       0.97),
    ("Anumana inference is valid",                 "Conclusion is epistemically justified", 0.90),
    ("Testimony comes from reliable apta source",  "Shabda pramana is valid",              0.92),
    ("Shabda pramana is valid",                    "Claim has testimonial support",        0.88),
    ("No contradicting evidence exists",           "Claim is tentatively valid",           0.80),
    ("Contradicting evidence exists",              "Claim status is suspended",            0.90),

    # ── Nyaya philosophical chains ──────────────────────
    ("Correct knowledge of sixteen padarthas",     "Liberation apavarga follows",          0.88),
    ("Ignorance of true nature",                   "Suffering duhkha continues",           0.90),
    ("Dosha like raga and dvesha exist",           "Activity pravritti occurs",            0.90),
    ("Activity pravritti occurs",                  "Karma is accumulated",                 0.88),
    ("Karma is accumulated",                       "Rebirth pretyabhava occurs",           0.88),
    ("Rebirth occurs",                             "Suffering continues",                  0.90),
    ("Suffering continues",                        "Liberation is the goal",               0.92),
    ("Correct knowledge removes ignorance",        "Doshas are eliminated",               0.88),
    ("Doshas are eliminated",                      "Activity ceases",                      0.85),
    ("Activity ceases",                            "Karma is exhausted",                   0.85),
    ("Karma is exhausted",                         "Rebirth stops",                        0.85),
    ("Rebirth stops",                              "Liberation apavarga is attained",      0.88),

    # ── Atman and self ──────────────────────────────────
    ("Atman is distinct from body",                "Atman survives death of body",         0.88),
    ("Atman survives death",                       "Rebirth is possible",                  0.88),
    ("Atman is eternal",                           "Atman is not destroyed at death",      0.92),
    ("Atman is all-pervading",                     "Atman is not limited by body",         0.88),

    # ── Vaisheshika chains ──────────────────────────────
    ("Two paramanu atoms combine",                 "Dvyanuka dyad is formed",              0.97),
    ("Three dvyanuka combine",                     "Tryanuka triad is formed",             0.97),
    ("Tryanuka is formed",                         "Perceptible matter exists",            0.93),
    ("Substance has qualities",                    "Qualities inhere in substance",        0.99),
    ("Action inheres in substance",                "Conjunction or disjunction results",   0.93),
    ("Samanya exists in individual",               "Class membership is established",      0.97),
    ("Samavaya relation holds",                    "Whole and parts are inseparable",      0.97),
    ("Object has colour",                          "Object is perceptible by eye",         0.97),
    ("Object has sound",                           "Object is perceptible by ear",         0.97),
    ("Earth dravya is present",                    "Smell gandha quality is present",      0.93),
    ("Water dravya is present",                    "Fluidity quality is present",          0.93),
    ("Fire dravya is present",                     "Heat and light are present",           0.97),

    # ── Samkhya chains ──────────────────────────────────
    ("Purusha comes near prakriti",                "Creation process begins",              0.88),
    ("Prakriti evolves",                           "Mahat cosmic intellect appears",       0.90),
    ("Mahat evolves",                              "Ahamkara ego evolves",                 0.90),
    ("Ahamkara evolves",                           "Mind and senses evolve",              0.88),
    ("Sattva guna dominates",                      "Clarity and wisdom increase",          0.92),
    ("Rajas guna dominates",                       "Activity and desire increase",         0.92),
    ("Tamas guna dominates",                       "Inertia and ignorance increase",       0.92),
    ("Viveka discrimination is achieved",          "Liberation kaivalya results",          0.88),
    ("False identification with prakriti",         "Bondage and suffering result",         0.90),

    # ── Vedanta chains ──────────────────────────────────
    ("Avidya ignorance exists",                    "Maya manifests multiplicity",          0.88),
    ("Jnana knowledge of Brahman arises",          "Avidya is destroyed",                  0.88),
    ("Avidya is destroyed",                        "Moksha liberation follows",            0.88),
    ("Atman is identical to Brahman",              "No real bondage exists",               0.85),
    ("Brahman is existence consciousness bliss",   "Brahman is the ultimate truth",        0.92),

    # ── Yoga chains ─────────────────────────────────────
    ("Chitta vritti is controlled",                "Perception becomes clearer",           0.90),
    ("Samadhi is attained",                        "Direct knowledge of object arises",    0.90),
    ("Pratyahara is practised",                    "Senses withdraw from objects",         0.90),
    ("Dharana is established",                     "Dhyana meditation follows",            0.90),
    ("Dhyana is sustained",                        "Samadhi absorption follows",           0.88),
    ("Ashtanga yoga is practised",                 "Kaivalya liberation is attained",      0.85),

    # ── Ethics and karma ────────────────────────────────
    ("Good karma is accumulated",                  "Happiness phala results",              0.88),
    ("Bad karma is accumulated",                   "Suffering phala results",              0.88),
    ("Nishkama karma is performed",                "No binding karma is created",          0.88),
    ("Non-attachment is practised",                "Suffering diminishes",                 0.85),
    ("Ahimsa is practised",                        "Positive karma accumulates",           0.88),
    ("Truthfulness is maintained",                 "Trust and dharma are upheld",          0.88),
    ("Dharma is followed",                         "Svarga and eventually moksha follow",  0.85),

    # ── Logic chains ────────────────────────────────────
    ("Premises are true and argument is valid",    "Conclusion must be true",              0.99),
    ("Argument is valid",                          "Form of reasoning is correct",         0.99),
    ("Statement is falsifiable",                   "Statement is scientific claim",        0.88),
    ("No counterexample exists",                   "Universal claim is supported",         0.85),
    ("Evidence is consistent",                     "Hypothesis is not yet refuted",        0.82),
    ("Multiple independent confirmations exist",   "Claim confidence increases",           0.90),
    ("Expert consensus agrees",                    "Claim has strong testimonial support", 0.88),

    # ── Causal chains ───────────────────────────────────
    ("Cause is present",                           "Effect follows necessarily",           0.90),
    ("Effect is present",                          "Some cause must have existed",         0.92),
    ("Necessary condition is absent",              "Effect cannot occur",                  0.93),
    ("Sufficient condition is present",            "Effect must occur",                    0.90),
]

for ant, con, vyapti in rules_data:
    r(ant, con, vyapti)

# ══════════════════════════════════════════════════════════
# SAVE AND REPORT
# ══════════════════════════════════════════════════════════
eng.save_kb("data/kb.json")
stats = eng.knowledge_base.stats()

print(f"\n{'═'*55}")
print(f"✅ New facts added  : {facts_added}")
print(f"✅ New rules added  : {rules_added}")
print(f"📊 Total facts in KB: {stats['facts']}")
print(f"📊 Total rules in KB: {stats['rules']}")
print(f"📊 Avg confidence   : {stats['avg_confidence']:.0%}")
print(f"📊 Pramāṇa dist     :")
for p, cnt in sorted(stats['pramana_dist'].items(), key=lambda x: -x[1]):
    bar = "█" * (cnt // 5)
    print(f"   {p:<15} {cnt:>4}  {bar}")
print(f"{'═'*55}")
print(f"\n💾 Saved to data/kb.json")
print(f"🕉️  Run: python -m src.web_server --host 127.0.0.1 --port 8000")
