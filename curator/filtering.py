"""Tani filtr WSTĘPNY (przed LLM): odrzuca oczywiste negatywy, żeby nie płacić tokenów za ich ocenę.

O zaliczeniu newsa do dobrych decyduje Claude (patrz llm.py), nie ten moduł. Z modułu używamy
`veto()`. Funkcja `classify()` i listy pozytywne zostają jako dokumentacja pierwotnego prototypu.

Zasady prototypu (kolejność ma znaczenie):
1. Jedno trafienie na liście negatywnej (tytuł lub opis) = odrzucenie. Zawsze, także dla
   źródeł zaufanych. Lista obejmuje przemoc, wojnę, wypadki, katastrofy, przestępstwa,
   zagrożenia, kryzysy i pogorszenia wskaźników.
2. Źródła dedykowane dobrym newsom (trusted): wystarczy brak trafień negatywnych.
3. Pozostałe źródła: wymagamy wyraźnego sygnału pozytywnego w TYTULE oraz łącznie
   co najmniej 2 punktów (tytuł liczy się podwójnie). News neutralny nie przechodzi.
Opcjonalny drugi etap (Claude API, patrz llm.py) może tylko odrzucać, nigdy dodawać.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# Polskie rdzenie: dopasowanie od początku słowa + dowolna końcówka.
NEG_PL = [
    "woj[nenskoy]", "wojsk", "armi", "atak", "zbroj", "rakiet", "bomb", "wybuch", "zamach",
    "terror", "nalot", "okupac", "inwazj", "konflikt", "zabij", "zabit", "zabić", "zabił", "zabój", "zgin", "zginą", "śmier", "zmar", "zwłok",
    "ofiar", "ranny", "rannych", "rania", "ranić", "wypad", "kolizj", "karambol", "katastrof",
    "tragedi", "tragiczn", "dramat", "pożar", "powódź", "powodzi", "trzęsien", "huragan",
    "tornad", "burz[aeyąę]", "wichur", "susz[aey]", "upał", "mróz", "lawin", "osuwisk", "ewakuac",
    "ostrzeż", "alarm", "zagroż", "niebezpiecz", "ryzyk", "obaw", "ostrzega", "kryzys",
    "recesj", "bankrut", "upadłoś", "upadek", "zwolnieni", "zwalnia", "likwidac", "deficyt",
    "przestęp", "morderc", "morderstw", "zabójstw", "kradzie", "okradz", "napad", "rabun", "gwałt",
    "molest", "pobi", "pobit", "bójk", "porwan", "areszt", "zatrzyma", "podejrzan", "oskarż",
    "akt oskarżenia", "skazan", "wyrok", "śledztw", "prokurat", "proces", "pozew", "oszust",
    "wyłudz", "korupc", "łapówk", "afer", "skandal", "kontrowers", "oburz", "krytyk",
    "protest", "strajk", "blokad", "sankcj", "embarg", "kar[aęy] ", "mandat", "grzywn",
    "epidemi", "pandemi", "zaraz[aęy]", "zakażen", "zachorowa", "zmarł", "umier", "samobój",
    "uzależn", "przemoc", "agresj", "ucieka", "uchodźc", "migrant", "kłótn", "spór", "sporu",
    "awari", "usterk", "wycof", "odwołan", "odwołuj", "zakaz", "zawieszon", "cyberatak",
    "wyciek", "hakers", "włam", "malware", "szpieg", "dezinform", "fake news", "propagand",
    "wzrost (cen|bezrobocia|inflacji|zachorowa|zadłużenia|deficytu|przestępczości|kosztów|rat|opłat|podatk)",
    "spadek (pkb|zysk|sprzedaż|sprzedaży|dochod|eksportu|produkcji|zatrudnienia|wynagrodz|liczby (dzieci|urodzeń))",
    "podwyżk\\w* (cen|opłat|podatk|stóp|rat)",
    "rekordow\\w* (deficyt|inflac|bezrobo|zadłuż|upał|susz|ceny)",
    "zagrożon", "wymiera", "wyginię", "wyginął", "topniej", "globalne ocieplenie",
    "zmiany klimat", "smog", "zanieczyszcz", "skażen", "toksyczn", "trując", "zatruc", "zatruj", "zatruty", "zatruci",
]

# Angielskie wyrażenia: pełne regexy ze słowem granicznym.
NEG_EN = [
    r"wars?\b", r"warfare", r"warship", r"wartime", r"military", r"troops?\b", r"army\b", r"missiles?\b",
    r"bomb\w*", r"explo(sion|des?)\b", r"attack\w*", r"terror\w*", r"invasion", r"invad\w*",
    r"airstrikes?", r"conflict", r"hostage", r"kill\w*", r"murder\w*", r"slain", r"dead\b", r"death\w*",
    r"die[sd]?\b", r"dying", r"fatal\w*", r"casualt\w*", r"victims?\b", r"injur\w*", r"wounded",
    r"crash\w*", r"collision", r"accident\w*", r"disaster\w*", r"tragedy", r"tragic", r"fires?\b",
    r"wildfires?", r"floods?\b", r"flooding", r"earthquakes?", r"hurricanes?", r"tornado\w*",
    r"storms?\b", r"droughts?", r"heat ?waves?", r"famine", r"evacuat\w*", r"warns?\b", r"warning",
    r"threat\w*", r"danger\w*", r"risks?\b", r"fears?\b", r"crisis", r"crises", r"recession",
    r"bankrupt\w*", r"layoffs?", r"lay(s|ing)? off", r"job cuts?", r"deficit", r"collapse\w*",
    r"crime\w*", r"criminal\w*", r"arrest\w*", r"charged\b", r"indict\w*", r"convict\w*",
    r"sentenced", r"prison", r"jailed", r"lawsuit", r"sues?\b", r"trial\b", r"fraud\w*", r"scam\w*",
    r"theft", r"stolen", r"robbery", r"assault\w*", r"abuse\w*", r"rape\w*", r"kidnap\w*",
    r"corrupt\w*", r"scandal\w*", r"controvers\w*", r"outrage", r"backlash", r"protest\w*",
    r"strikes?\b", r"sanctions?", r"ban(s|ned)?\b", r"epidemic", r"pandemic", r"outbreak",
    r"infect\w*", r"suicide", r"overdose", r"violence", r"violent", r"cyber ?attack\w*",
    r"hack(ed|ers?|ing)\b", r"data breach", r"leak\w*", r"recall(s|ed)?\b", r"shortage",
    r"inflation (rises?|surges?|jumps?|soars?)", r"(prices?|unemployment|costs?) (rise|rises|rose|surge|soar|jump)s?",
    r"endangered", r"extinct\w*", r"climate change", r"global warming", r"pollut\w*",
    r"toxic", r"poison\w*", r"refugees?", r"migrants?", r"dispute", r"slump\w*", r"plunge\w*",
    r"cancer deaths?", r"loses?\b", r"lost\b", r"fail(s|ed|ure)?\b", r"worst", r"decline[sd]?\b",
]

POS_PL = [
    "odkry", "odkryc", "przełom", "sukces", "wynalaz", "innowac", "rekord(?!ow\\w* (deficyt|inflac))",
    "uratow", "uratuj", "wyleczo", "wyleczy", "skuteczn\\w* (lek|terapi|szczepion)", "nowy lek", "nowa terapia",
    "nagrod", "wyróżni", "laureat", "zwycięs", "wygra", "triumf", "mistrz", "medal",
    "poprawa", "poprawi", "popraw", "wzrost (pkb|zatrudnienia|płac|wynagrodzeń|dochodów|eksportu|sprzedaży|inwestycji|średniej długości)",
    "spadek (bezrobocia|ubóstwa|inflacji|przestępczości|śmiertelności|zanieczyszczeń|emisji)",
    "najniższe bezrobocie", "najniższ\\w* (bezrobocie|inflacj)",
    "charytat", "wolontar", "zbiórk", "datek", "darowizn", "dobroczyn", "pomogł", "pomoc dla", "wsparci",
    "ocalon", "odnowion", "odbudow", "przywróc", "odrodz", "chronion\\w* gatun", "populacja .{0,30}(rośnie|wzrosła|odbudow)",
    "odnawialn", "zielon\\w* energi", "energia słoneczn", "farma wiatrow", "recykling", "rekultywac",
    "nowa szkoła", "nowy szpital", "otwarto", "otwarcie", "powstanie", "powstał", "ruszy", "uruchomi",
    "porozumieni", "pojedna", "pokój", "traktat", "umowa pokojowa", "szczepion", "wyeliminow", "pokonał",
    "przeszczep", "naukow", "badacze", "badaczy", "wynik[iu] badań", "astronom", "teleskop",
    "cud", "wzruszając", "radość", "szczęśli", "uśmiech", "adopcj", "uratowan",
]

POS_EN = [
    r"discover\w*", r"breakthrough", r"success\w*", r"invent\w*", r"innovat\w*", r"record[- ](high|low|breaking|number)",
    r"rescu\w*", r"saves?\b", r"saved\b", r"cure[sd]?\b", r"cured", r"remission", r"new (drug|treatment|therapy|vaccine)",
    r"award\w*", r"wins?\b", r"won\b", r"winner", r"victory", r"triumph", r"champion\w*", r"medal\w*", r"prize",
    r"improv\w*", r"progress", r"milestone", r"(poverty|unemployment|crime|mortality|emissions) (falls?|drops?|declines?|fell|dropped)",
    r"(lowest|record low) (unemployment|poverty|crime|emissions)", r"(growth|rise|increase)s? in (employment|wages|incomes?|literacy|life expectancy)",
    r"charit\w*", r"volunteer\w*", r"donat\w*", r"fundrais\w*", r"philanthrop\w*", r"generous\w*", r"kindness",
    r"restor\w*", r"rebuil\w*", r"revive\w*", r"recover(s|ed|y)\b", r"rewild\w*", r"reintroduc\w*", r"population (rebounds?|grows?|recovers?|increases?)",
    r"renewables?", r"solar", r"wind farm", r"clean energy", r"recycl\w*", r"reforest\w*",
    r"opens?\b", r"opened", r"launch(es|ed)?\b", r"peace (deal|agreement|treaty)", r"agreement",
    r"vaccin\w*", r"eradicat\w*", r"eliminat\w*", r"transplant\w*", r"scientists?", r"researchers?", r"study finds",
    r"telescope", r"adopt(s|ed|ion)\b", r"reunit\w*", r"heartwarming", r"inspiring", r"hope\w*", r"joy\w*",
]


def _compile(patterns: list[str], suffix: str = "") -> re.Pattern[str]:
    return re.compile(r"(?<!\w)(?:" + "|".join(f"(?:{p}){suffix}" for p in patterns) + r")", re.IGNORECASE)


_NEG = _compile(NEG_PL, r"\w*")
_NEG_EN = re.compile(r"\b(?:" + "|".join(NEG_EN) + r")", re.IGNORECASE)
_POS = _compile(POS_PL, r"\w*")
_POS_EN = re.compile(r"\b(?:" + "|".join(POS_EN) + r")", re.IGNORECASE)


@dataclass(frozen=True)
class Verdict:
    accepted: bool
    reason: str
    score: int = 0


def _hits(rx_pl: re.Pattern[str], rx_en: re.Pattern[str], text: str) -> set[str]:
    found = {m.group(0).lower() for m in rx_pl.finditer(text)}
    found |= {m.group(0).lower() for m in rx_en.finditer(text)}
    return found


def negative_hits(text: str) -> set[str]:
    return _hits(_NEG, _NEG_EN, text)


def positive_hits(text: str) -> set[str]:
    return _hits(_POS, _POS_EN, text)


def classify(title: str, summary: str, trusted: bool = False) -> Verdict:
    """Zwraca werdykt dla jednego newsa. Wynik zawsze jawnie uzasadniony (reason)."""
    title = title or ""
    body = f"{title} {summary or ''}"
    neg = negative_hits(body)
    if neg:
        return Verdict(False, f"negatywne: {', '.join(sorted(neg)[:3])}")
    if not title.strip():
        return Verdict(False, "brak tytułu")
    pos_title = positive_hits(title)
    pos_body = positive_hits(body)
    score = 2 * len(pos_title) + len(pos_body - pos_title)
    if trusted:
        return Verdict(True, "źródło dobrych newsów, brak sygnałów negatywnych", score)
    if not pos_title:
        return Verdict(False, "brak sygnału pozytywnego w tytule", score)
    if score < 2:
        return Verdict(False, "zbyt słaby sygnał pozytywny", score)
    return Verdict(True, f"pozytywne: {', '.join(sorted(pos_title | pos_body)[:3])}", score)


def veto(title: str, summary: str) -> str | None:
    """Zwraca powód weta (trafienia z listy negatywnej) albo None, gdy news może iść do oceny LLM."""
    hits = negative_hits(f"{title or ''} {summary or ''}")
    return ", ".join(sorted(hits)[:3]) if hits else None
