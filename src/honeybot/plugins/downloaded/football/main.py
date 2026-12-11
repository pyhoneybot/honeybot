"""
[football.py]
Football Plugin

[About]
Given the event and year as parameters, the plugin will return the country
that won the event that year (and the runner-up).
Given the event and country as parameters, the plugin will return how many
times (how many trophies) that country has won the event.

[Commands]
>>> .football <<event>> <<year/country>>
returns a string with all the information
>>> .football <<event>> <<all>>
returns a table with all the winners of all the years

Events: wc (FIFA World Cup), eu (UEFA Euro)
"""

# year: [winner, runner-up]
dataWorldCup = {
    "1930": ["Uruguay", "Argentina"],
    "1934": ["Italy", "Czechoslovakia"],
    "1938": ["Italy", "Hungary"],
    "1950": ["Uruguay", "Brazil"],
    "1954": ["West Germany", "Hungary"],
    "1958": ["Brazil", "Sweden"],
    "1962": ["Brazil", "Czechoslovakia"],
    "1966": ["England", "West Germany"],
    "1970": ["Brazil", "Italy"],
    "1974": ["West Germany", "Netherlands"],
    "1978": ["Argentina", "Netherlands"],
    "1982": ["Italy", "West Germany"],
    "1986": ["Argentina", "West Germany"],
    "1990": ["West Germany", "Argentina"],
    "1994": ["Brazil", "Italy"],
    "1998": ["France", "Brazil"],
    "2002": ["Brazil", "Germany"],
    "2006": ["Italy", "France"],
    "2010": ["Spain", "Netherlands"],
    "2014": ["Germany", "Argentina"],
    "2018": ["France", "Croatia"],
    "2022": ["Argentina", "France"],
}

dataEuro = {
    "1960": ["USSR", "Yugoslavia"],
    "1964": ["Spain", "USSR"],
    "1968": ["Italy", "Yugoslavia"],
    "1972": ["West Germany", "USSR"],
    "1976": ["Czechoslovakia", "West Germany"],
    "1980": ["West Germany", "Belgium"],
    "1984": ["France", "Spain"],
    "1988": ["Netherlands", "USSR"],
    "1992": ["Denmark", "Germany"],
    "1996": ["Germany", "Czech Republic"],
    "2000": ["France", "Italy"],
    "2004": ["Greece", "Portugal"],
    "2008": ["Spain", "Germany"],
    "2012": ["Spain", "Italy"],
    "2016": ["Portugal", "France"],
    "2020": ["Italy", "England"],
    "2024": ["Spain", "England"],
}

EVENTS = {
    "wc": ("FIFA World Cup", dataWorldCup),
    "worldcup": ("FIFA World Cup", dataWorldCup),
    "world-cup": ("FIFA World Cup", dataWorldCup),
    "eu": ("UEFA Euro", dataEuro),
    "euro": ("UEFA Euro", dataEuro),
    "euros": ("UEFA Euro", dataEuro),
    "uefa": ("UEFA Euro", dataEuro),
}

# Historical names that are the same country when counting trophies,
# e.g. West Germany's titles count towards Germany.
COUNTRY_ALIASES = {
    "west germany": "germany",
    "soviet union": "ussr",
    "holland": "netherlands",
}

USAGE = (
    "Usage: .football <<wc/eu>> <<year/country/all>> "
    "(events: wc = FIFA World Cup, eu = UEFA Euro)"
)


def _event_data(event):
    return EVENTS.get(event.lower())


def _normalise_country(country):
    name = country.lower()
    return COUNTRY_ALIASES.get(name, name)


def _according_to_year(year, event):
    event_info = _event_data(event)
    if event_info is None:
        return USAGE
    event_name, data_event = event_info

    if year in data_event:
        data = data_event.get(year)
        return f"{event_name} {year}\nWinner: {data[0]}\nRunner-up: {data[1]}"
    else:
        return "No results for that year"


def _according_to_country(country, event):
    event_info = _event_data(event)
    if event_info is None:
        return USAGE
    event_name, data_event = event_info

    wanted = _normalise_country(country)
    years_won = [
        year for year, value in data_event.items() if _normalise_country(value[0]) == wanted
    ]

    if not years_won:
        return f"The country: {country} has not won the {event_name}"

    return (
        f"{country} has won the {event_name} {len(years_won)} time(s): " f"{', '.join(years_won)}"
    )


def _create_table(max_len, word):
    white_characters = max_len - len(word)
    text = ""
    for _ in range(white_characters // 2):
        text += " "
    text += word
    for _ in range(white_characters // 2, white_characters):
        text += " "
    text += "|"
    return text


def _all_the_winners(event):
    event_info = _event_data(event)
    if event_info is None:
        return USAGE
    event_name, data_event = event_info

    text = f"{event_name}\n"

    max_for_winner = max(len(value[0]) for value in data_event.values())
    max_for_winner = max(max_for_winner, len("Winner"))
    max_for_runner_up = max(len(value[1]) for value in data_event.values())
    max_for_runner_up = max(max_for_runner_up, len("Runner-up"))

    text += "|Year|"
    text += _create_table(max_for_winner, "Winner")
    text += _create_table(max_for_runner_up, "Runner-up")
    text += "\n"

    for key in data_event.keys():
        text += "|" + key + "|"
        temp = data_event.get(key)
        text += _create_table(max_for_winner, temp[0])
        text += _create_table(max_for_runner_up, temp[1])
        text += "\n"

    return text


class Plugin:
    def __init__(self):
        pass

    def run(self, incoming, methods, info, bot_info):
        try:
            if info["command"] != "PRIVMSG":
                return
            msgs = info["args"][1].split()
            if not msgs or msgs[0] != ".football":
                return
            if len(msgs) == 1:
                methods["send"](info["address"], USAGE)
            elif len(msgs) >= 3:
                if msgs[2].lower() == "all":
                    methods["send"](info["address"], _all_the_winners(msgs[1]))
                elif msgs[2].isnumeric() and len(msgs) == 3:
                    methods["send"](info["address"], _according_to_year(msgs[2], msgs[1]))
                else:
                    # country names may contain spaces, e.g. ".football wc West Germany"
                    country = " ".join(msgs[2:])
                    methods["send"](info["address"], _according_to_country(country, msgs[1]))
            else:
                methods["send"](info["address"], USAGE)
        except Exception as e:
            print("Something Wrong. There is a Plugin Error: ", e)
